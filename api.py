from aiohttp import web
from object_storage import ObjectStorage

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
        return web.json_response(payload, status=201)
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
        return web.json_response(payload, status=201)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)
    

async def upload_object(request):
    try:
        data = await request.json()
        bucket_name = data.get('bucket_name')
        data = data.get('data')
        content_type = data.get('content_type')

        object_id = storage.upload_object(bucket_name, data, content_type)
        payload = {
            "message": "object uploaded successfully",
            "bucket_name": bucket_name,
            "content_type": content_type,
            "object_id": object_id
        }
        return web.json_response(payload, status=201)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)

async def get_objects(request):
    try:
        object = ""
        data = await request.json()
        bucket_name = data.get('bucket_name')
        object_id = data.get('object_id')

        for chunk in storage.get_object(bucket_name, object_id):
            object+=chunk

        payload = {
            "message": "objects retrieved successfully",
            "objects": object
        }
        return web.json_response(payload, status=201)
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
        return web.json_response(payload, status=201)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)

async def list_objects(request):
    try:
        bucket_name = request.match_info['bucket_name']
        offset = int(request.query.get('offset', 0))
        limit = int(request.query.get('limit', 0))

        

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
        return web.json_response(payload, status=201)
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
        return web.json_response(payload, status=201)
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
        return web.json_response(payload, status=201)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)
    
app = web.Application()
app.add_routes([web.get('/', server),
                web.post('/bucket', create_bucket),
                web.get('/list-buckets', list_buckets),
                web.delete('/delete-bucket/{bucket_name}', delete_bucket),
                web.post('/upload-objects', upload_object),
                web.get('/get-objects', get_objects),
                web.delete('/delete-object/{bucket_name}/{object_id}', delete_object),
                web.get('/list-objects/{bucket_name}', list_objects),
                web.get('/get-metadata/{bucket_name}/{object_id}', get_metadata),
                web.get('/verify-object/{bucket_name}/{object_id}', verify_object),
                web.get('/object-exists/{bucket_name}/{object_id}', object_exists)])

if __name__ == '__main__':
    web.run_app(app)
