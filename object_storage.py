from pathlib import Path
import re
import uuid
import time
import json
import hashlib
import io

class ObjectStorage():
    def __init__(self, target_dir:str):
        self.target_dir = Path(target_dir)
        Path(self.target_dir).mkdir(parents=True, exist_ok=True)

    def validate_bucket_name(self, bucket_dir:str):
        pattern = "^[a-z0-9-]+$"
        if bucket_dir and isinstance(bucket_dir, str):
            is_match = re.fullmatch(pattern, bucket_dir)
        else:
            is_match = None
        if is_match is None:
            raise ValueError('bucket directory not accepted')
        else:
            return bucket_dir

    def create_bucket(self, bucket_dir:str):
        bucket_path = self.validate_bucket_name(bucket_dir)

        bucket_path = self.target_dir / Path(bucket_path)
        Path(bucket_path).mkdir(parents=True)
        return 'bucket created'

    def generate_object_id(self):
        object_id = uuid.uuid4()
        return str(object_id)

    def hash_object(self, path:str):
        hasher = hashlib.sha256()
        with open(path, 'rb') as f:
            while True:
                chunk = f.read(1024*1024)
                if not chunk:
                    break
                hasher.update(chunk)

            return hasher.hexdigest()

    def upload_object(self, bucket_name:str, data, content_type:str):
        size = 0
        bucket_path = self.validate_bucket_name(bucket_name)

        metadata = self.validate_bucket_name('metadata')        

        path = self.target_dir / Path(bucket_path)
        if path.is_dir():
            file_id = self.generate_object_id()
            file_path = path / Path(f'{file_id}.tmp')
            metadata_path = path / Path(metadata)
            Path(metadata_path).mkdir(parents=True, exist_ok=True)
            json_path = metadata_path / Path(f'{file_id}.tmp')
            new_path =  path / Path(file_id)
            new_metadata_path = metadata_path/Path(f'{file_id}.json')
            try:
                with open(file_path, 'wb') as f:
                    hasher = hashlib.sha256()
                    while True:
                        chunk = data.read(1024**2)
                        if not chunk:
                            break
                        f.write(chunk)
                        hasher.update(chunk)
                        size+=len(chunk)
                    digest_hex = hasher.hexdigest()
                    
                to_write = {
                        "object_id": file_id,
                        "size": size,
                        "content_type": content_type,
                        "uploaded_at": time.time(),
                        "checksum": digest_hex
                    }
                    
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(to_write, f, indent=4)

                file_path.rename(new_path)
                json_path.rename(new_metadata_path)
            except Exception:
                    if file_path.exists():
                        file_path.unlink(missing_ok=True)
                    if new_path.exists():
                        new_path.unlink(missing_ok=True)
                    if json_path.exists():
                        json_path.unlink(missing_ok=True)
                    if new_metadata_path.exists():
                        new_metadata_path.unlink(missing_ok=True)
                    raise
            return file_id
        else:
            raise FileNotFoundError('path does not exist')

    def validate_uuid(self, value:str):
        try:
            uuid.UUID(value)
            return True
        except (ValueError, AttributeError, TypeError):
            return False

    def resolve_path(self, bucket_name:str, object_id:str):
        bucket_path = self.validate_bucket_name(bucket_name)
        validated_object_id = self.validate_uuid(object_id)
        path = self.target_dir / Path(bucket_path)
        if validated_object_id:
            object_path = path / Path(object_id)
        else:
            raise KeyError('object id is not a valid uuid')
        if path.is_dir():
            if object_path.exists():
                return object_path
            raise FileNotFoundError('file not found')
        raise NotADirectoryError('bucket dir does not exist')

    def get_object(self, bucket_name:str, object_id):
        path = self.resolve_path(bucket_name=bucket_name, object_id=object_id)
        with open(path, 'rb') as f:
            while True:
                chunk = f.read(1024**2)
                if not chunk:
                    break
                yield chunk

    def delete_object(self, bucket_name:str, object_id:str):
        path = self.resolve_path(bucket_name=bucket_name, object_id=object_id)
        path.unlink(missing_ok=True)
        metadata_path = path.parent / Path('metadata') / Path(f'{object_id}.json')
        metadata_path.unlink(missing_ok=True)
        return 'file deleted'

    def list_objects(self, bucket_name:str, limit=10, offset=0):
        bucket_path = self.validate_bucket_name(bucket_name)
        files = []
        path = self.target_dir/Path(bucket_path)
        if path.is_dir():
            for f in path.iterdir():
                if f.is_file():
                    files.append(f.name)
            if offset >= 0 and limit >= 1 and type(offset) is int and type(limit) is int:
                files.sort()
                return files[offset:offset+limit]
            raise ValueError('limit and offset must be positive intergers')
        raise NotADirectoryError('bucket dir does not exist')

    def get_metadata(self, bucket_name:str, object_id:str):
        path = self.resolve_path(bucket_name=bucket_name, object_id=object_id)
        metadata_path = path.parent / Path('metadata') / Path(f'{object_id}.json')
        if metadata_path.exists():
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        raise FileNotFoundError('file not found')

    def verify_object(self, bucket_name:str, object_id:str):
        path = self.resolve_path(bucket_name=bucket_name, object_id=object_id)
        metadata_path = path.parent / Path('metadata') / Path(f'{object_id}.json')
        data = {}
        if metadata_path.exists():
            with open(metadata_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if path.exists() and data['checksum'] == self.hash_object(path):
                return True
            return False
        raise FileNotFoundError('file not found')

    def delete_bucket(self, bucket_name:str):
        bucket_path = self.validate_bucket_name(bucket_name)
        path = self.target_dir / Path(bucket_path)
        if path.is_dir():
            if self.list_objects(bucket_name, 1, 0) == []:
                path.rmdir()
            else:
                raise FileExistsError('delete all objects in bucket before deletion')
        else:
            raise NotADirectoryError('bucket does not exist')

    def object_exists(self, bucket_name:str, object_id:str):
        try:
            path = self.resolve_path(bucket_name=bucket_name, object_id=object_id)
            return True
        except (FileNotFoundError):
            return False

    def list_buckets(self):
        folders = []
        for f in self.target_dir.iterdir():
            if f.is_dir():
                folders.append(f.name)

        return folders

# storage = ObjectStorage('bucket')
# # for chunk in storage.get_object('profile-images', '1a923bef-ee96-48e2-8223-5248c6b0c7fb'):
# #     print(chunk)
# print(storage.upload_object('profile-images', io.BytesIO(b''), 'image/png'))