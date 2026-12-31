# Object Storage System

A lightweight object storage system built from scratch using **Python and aiohttp**. The project implements a local filesystem-based storage engine and exposes its functionality through an asynchronous HTTP API.

The system supports bucket management, object uploads and downloads, metadata management, checksum verification, and paginated object listing. It also uses streaming to handle file transfers in chunks rather than requiring entire files to be loaded into memory.

## Features

### Storage Engine

- **Bucket Management:** Create, list, and delete storage buckets.
- **Object Upload:** Store files using uniquely generated UUIDs.
- **Object Download:** Retrieve stored objects through streaming.
- **Object Deletion:** Delete individual objects.
- **Metadata Management:** Store metadata in JSON files alongside objects.
- **Checksum Verification:** Generate and verify SHA-256 checksums to detect data changes.
- **Object Existence:** Check whether an object exists.
- **Object Listing:** List objects with pagination using limit and offset.
- **Input Validation:** Validate bucket names and object identifiers.
- **Temporary Files:** Use temporary files during uploads before finalizing stored objects.

### HTTP API

The storage engine is exposed through an HTTP API built with aiohttp.

- REST endpoints for bucket and object operations.
- Asynchronous request handling.
- Streaming HTTP uploads and downloads.
- Background thread execution for synchronous storage operations that would otherwise block the event loop.
- Support for concurrent upload requests.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| aiohttp | Asynchronous HTTP server and client |
| asyncio | Asynchronous execution and concurrency |
| pathlib | Filesystem and path management |
| UUID | Unique object identification |
| hashlib | SHA-256 checksum generation |
| JSON | Object metadata storage |
| shortuuid | Unique temporary filename generation |

## Architecture

The project consists of two main components:

1. **Object Storage Engine:** Responsible for interacting with the filesystem, managing buckets, storing objects, and maintaining metadata.
2. **HTTP API:** Provides HTTP endpoints through which clients interact with the storage engine.

### Request Flow

```text
          Client
            |
            | HTTP Request
            v
      aiohttp API
            |
            | Validates Request
            v
    Object Storage Engine
            |
       +----+-----+
       |          |
       v          v
   Object      Metadata
    Files        JSON
       |          |
       +----+-----+
            |
            v
       HTTP Response
            |
            v
          Client
```

## Project Structure

```text
Object-Storage/
│
├── object_storage.py
│
├── api.py
│
├── test.py
│
├── api/
│   ├── bucket-name/
│   │   ├── object-uuid
│   │   └── metadata/
│   │       └── object-uuid.json
│   │
│   └── ...
│
└── README.md
```

The storage directory is created and managed by the storage engine. The actual directory structure may vary depending on the configured storage root.

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the API server

Run the API entry-point file:

```bash
python api.py
```

The server is configured to run locally on:

```text
http://localhost:8080
```

## API Documentation

The following endpoints expose the storage engine's functionality.

Base URL:

```text
http://localhost:8080
```

### Health Check

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check whether the API server is responding. |

### Bucket Operations

| Method | Endpoint | Description |
|---|---|---|
| POST | `/bucket` | Create a bucket. |
| GET | `/list-buckets` | Retrieve available buckets. |
| DELETE | `/delete-bucket/{bucket_name}` | Delete an empty bucket. |

**Create Bucket**

Request:

```http
POST /bucket
Content-Type: application/json
```

```json
{
    "name": "images"
}
```

### Object Operations

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload-objects/{bucket_name}` | Upload an object. |
| GET | `/get-objects/{bucket_name}/{object_id}` | Download an object. |
| DELETE | `/delete-object/{bucket_name}/{object_id}` | Delete an object. |
| GET | `/list-objects/{bucket_name}` | List objects in a bucket. |
| GET | `/get-metadata/{bucket_name}/{object_id}` | Retrieve object metadata. |
| GET | `/verify-object/{bucket_name}/{object_id}` | Verify an object's checksum. |
| GET | `/object-exists/{bucket_name}/{object_id}` | Check whether an object exists. |

**Upload Object**

Request:

```http
POST /upload-objects/images
Content-Type: application/octet-stream
```

The request body contains the raw binary file data.

The API returns an object ID after a successful upload.

Example response:

```json
{
    "message": "object uploaded successfully",
    "bucket_name": "images",
    "content_type": "application/octet-stream",
    "object_id": "generated-object-uuid"
}
```

**Download Object**

```http
GET /get-objects/images/{object_id}
```

Returns the object as a streamed HTTP response.

**List Objects**

```http
GET /list-objects/images?limit=10&offset=0
```

- `limit`: Maximum number of objects to retrieve.
- `offset`: Number of objects to skip.

**Retrieve Metadata**

```http
GET /get-metadata/images/{object_id}
```

