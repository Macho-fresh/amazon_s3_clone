from aiohttp import web
from object_storage import ObjectStorage
from pathlib import Path
import shortuuid
import asyncio

storage = ObjectStorage('api')

async def server(request):

    text = 'Hello World'
    return web.Response(text=text)

async def create_bucket(request):
    try:
        data = await request.json()
        bucket_name = data.get('name')
        storage.create_bucket(bucket_name)
        payload = {
            "message": "bucket created successfully",
            "bucket": f"{bucket_name}"
        }
        return web.json_response(payload, status=201)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)


async def list_buckets(request):
    try:
        buckets = storage.list_buckets()
        payload = {
            "message": "buckets listed successfully",
            "buckets": buckets
        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)


async def delete_bucket(request):
    try:
        bucket = request.match_info['bucket_name']
        buckets = storage.delete_bucket(bucket)
        payload = {
            "message": "bucket deleted successfully",
            "bucket_name": bucket
        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)
    

async def upload_object(request):
    temp_file = None
    try:
        bucket_name = request.match_info['bucket_name']
        content_type = request.headers.get('Content-Type', 'application/octet-stream')
        short_uuid = shortuuid.uuid()
        temp_file = Path(__file__).resolve().parent / f'{short_uuid}.tmp'

        with open(temp_file, 'wb') as f:
            async for chunk in request.content.iter_chunked(1024**2):
                f.write(chunk)
    

        with open(temp_file, 'rb') as w:
            object_id = await asyncio.to_thread(storage.upload_object,bucket_name, w, content_type)


        payload = {
            "message": "object uploaded successfully",
            "bucket_name": bucket_name,
            "content_type": content_type,
            "object_id": object_id
        }
        return web.json_response(payload, status=201)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise
    finally:
        if temp_file is not None:
            temp_file.unlink(missing_ok=True)

def get_next_chunk(iterator):
    try:
        return True, next(iterator)
    except StopIteration:
        return False, None

async def get_objects(request):
    try:

        bucket_name = request.match_info['bucket_name']
        object_id = request.match_info['object_id']

        metadata = storage.get_metadata(bucket_name, object_id)
        content_type = metadata['content_type']
        content_length = metadata['size']

        response = web.StreamResponse(
            status=200,
            headers={
                'Content-Type': content_type,
                'Content-Length': str(content_length)
            }
        )
        iterator = storage.get_object(bucket_name, object_id)
        await response.prepare(request)
        while True:
            has_chunk, chunk = await asyncio.to_thread(get_next_chunk, iterator)
            if not has_chunk:
                break
            await response.write(chunk)

        await response.write_eof()
        return response
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)


async def delete_object(request):
    try:
        bucket_name = request.match_info['bucket_name']
        object_id = request.match_info['object_id']

        storage.delete_object(bucket_name, object_id)

        payload = {
            "message": "object deleted successfully",
            "object_id": object_id
        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)

async def list_objects(request):
    try:
        bucket_name = request.match_info['bucket_name']
        offset = int(request.query.get('offset', 0))
        limit = int(request.query.get('limit', 10))

        

        objects = storage.list_objects(bucket_name, limit, offset)

        payload = {
            "message": "objects listed successfully",
            "objects": objects
        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)

async def get_metadata(request):
    try:
        bucket_name = request.match_info['bucket_name']
        object_id = request.match_info['object_id']

        metadata = storage.get_metadata(bucket_name, object_id)

        payload = {
            "message": "metadata loaded successfully",
            "metadata": metadata
        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)


async def verify_object(request):
    try:
        bucket_name = request.match_info['bucket_name']
        object_id = request.match_info['object_id']

        object = storage.verify_object(bucket_name, object_id)

        if object:
            payload = {
                "message": "object still the same"
            }
        else:
            payload = {
                            "message": "object has changed"
                        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)


async def object_exists(request):
    try:
        bucket_name = request.match_info['bucket_name']
        object_id = request.match_info['object_id']

        exists = storage.object_exists(bucket_name, object_id)

        if exists:
            payload = {
                "message": "object exists"
            }
        else:
            payload = {
                            "message": "object does not exist"
                        }
        return web.json_response(payload, status=200)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)
    
app = web.Application()
app.add_routes([web.get('/', server),
                web.post('/bucket', create_bucket),
                web.get('/list-buckets', list_buckets),
                web.delete('/delete-bucket/{bucket_name}', delete_bucket),
                web.post('/upload-objects/{bucket_name}', upload_object),
                web.get('/get-objects/{bucket_name}/{object_id}', get_objects),
                web.delete('/delete-object/{bucket_name}/{object_id}', delete_object),
                web.get('/list-objects/{bucket_name}', list_objects),
                web.get('/get-metadata/{bucket_name}/{object_id}', get_metadata),
                web.get('/verify-object/{bucket_name}/{object_id}', verify_object),
                web.get('/object-exists/{bucket_name}/{object_id}', object_exists)])

if __name__ == '__main__':
    web.run_app(app)
