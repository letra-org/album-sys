# Letra Album System

## Setup

Run this command to setup the environment.

```bash
uv sync
cp .env.example .env
# then edit the .env file
```

Download test images and inject metadata:

```bash
uv run python data/setup.py
```

Then start up the server:

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

## APIs

### Generate caption

```
POST /api/v1/caption
```

Generate a social media caption for the given image.

**Request:** Multipart form with `file` field.

```bash
curl -X POST http://localhost:8000/api/v1/caption \
  -F "file=@path/to/image.jpg" \
  -o output.json
```

Example:

```bash
curl -X POST http://localhost:8000/api/v1/caption `
  -F "file=@data/injected/stop2_001.jpg" `
  -o output.json
```

Note: Use backtick `` ` `` for line continuation on Windows PowerShell.

### Generate travel timeline

```
POST /api/v1/album
```

Receive a list of images and create a travel timeline.

**Request:** Multipart form with multiple `files` fields.

```bash
curl -X POST http://localhost:8000/api/v1/album `
  -F "files=@data/injected/stop1_001.jpg" `
  -F "files=@data/injected/stop1_002.jpg" `
  -F "files=@data/injected/stop2_001.jpg" `
  -F "files=@data/injected/stop3_001.jpg" `
  -F "files=@data/injected/stop3_002.jpg" `
  -F "files=@data/injected/stop3_003.jpg" `
  -o output.json
```

## Output

Visit `http://localhost:8000/docs` for interactive API docs.

Or read the schema in [schemas.py](app/schemas.py).

I did some sample runs, view the results in [out](out) directory.
