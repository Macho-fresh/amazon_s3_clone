import object_storage
import io

def test():
    storage = object_storage.ObjectStorage('test-dir')
    storage.create_bucket('images')
    original_data = b"Hello Object Storage!"
    object_id = storage.upload_object(
        bucket_name="images",
        data=io.BytesIO(original_data),
        content_type="text/plain"
    )
    downloaded_object = storage.get_object('images', object_id)
    print(f'downloaded_objects: {downloaded_object}')
    print(f'paginated 0-5 {storage.list_objects('images', 5, 0)}')
    print(f'metadata: {storage.get_metadata('images', object_id)}')
    print(f'object is valid: {storage.verify_object('images', object_id)}')
    print(f'object exists: {storage.object_exists('images', object_id)}')

test()