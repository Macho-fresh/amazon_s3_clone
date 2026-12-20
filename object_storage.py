from pathlib import Path
import re

class ObjectStorage():
    def __init__(self, target_dir:str):
        self.target_dir = Path(target_dir)
        Path(self.target_dir).mkdir(parents=True, exist_ok=True)

        
    def validate_bucket_name(self, bucket_dir:str):
        pattern = "^[a-z0-9-]+$"
        if bucket_dir:
            is_match = re.fullmatch(pattern, bucket_dir)
        if bucket_dir is None or '/' in bucket_dir or '..' in bucket_dir or is_match == None:
            return 'bucket directory not accepted'
        else:
            return bucket_dir


    def create_bucket(self, bucket_dir:str):
        bucket_path = self.validate_bucket_name(bucket_dir)

        bucket_path = self.target_dir / Path(bucket_path)
        Path(bucket_path).mkdir(parents=True, exist_ok=True)
