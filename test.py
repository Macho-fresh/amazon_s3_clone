# import object_storage
# import io

# ----------------object storage tests-------------------------

# def test():
#     storage = object_storage.ObjectStorage('test-dir')
#     storage.create_bucket('images')
#     original_data = b"Hello Object Storage!"
#     object_id = storage.upload_object(
#         bucket_name="images",
#         data=io.BytesIO(original_data),
#         content_type="text/plain"
#     )
#     downloaded_object = storage.get_object('images', object_id)
#     print(f'downloaded_objects: {downloaded_object}')
#     print(f'paginated 0-5 {storage.list_objects('images', 5, 0)}')
#     print(f'metadata: {storage.get_metadata('images', object_id)}')
#     print(f'object is valid: {storage.verify_object('images', object_id)}')
#     print(f'object exists: {storage.object_exists('images', object_id)}')

# test()


import asyncio
import aiohttp
from pathlib import Path

URL = "http://localhost:8080"

# ----------------api tests-------------------------

async def upload(session, file_path, bucket):
    data = Path(file_path).read_bytes()

    headers = {
        'Content-Type': 'application/octet-stream'
    }
    async with session.post(f'{URL}/upload-objects/{bucket}', headers=headers, data=data) as response:
        res = await response.json()
        return res, response.status


# concurrent test
async def main():
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(
            upload(session, r"C:\Users\User\Pictures\40462096656971501.jfif", "api"),
            upload(session, r"C:\Users\User\Pictures\jjk1.jpg", "api"),
            upload(session, r"C:\Users\User\Pictures\jjk2.jpg", "api")
        )
        print(results)

    
asyncio.run(main())

# implement race condition test soon