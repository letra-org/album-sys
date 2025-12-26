# Letra Album System

## Setup

Run this command to setup the environment.

```bash
uv sync
cp .env.example .env
# then edit the .env file
```

Then start up the server using this command.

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

For example:

```bash
# cd to the root directory first
cd album-sys

# then run the following command
curl -X POST http://localhost:8000/api/v1/caption \
  -F "file=@data/test/injected/stop2_001.jpg" \
  -o output.json
```

Then look for `output.json` in the current directory.

Note: Replace the "\" (backslash) with "`" (backtick) on Windows machines.

### Generate travel timeline

```
POST /api/v1/album
```

Receive a list of images and create a travel timeline.

**Request:** Multipart form with multiple `files` fields.

Same way, quick command to test the API:

```bash
curl -X POST http://localhost:8000/api/v1/album `
  -F "files=@data/test/injected/stop1_001.jpg" `
  -F "files=@data/test/injected/stop1_002.jpg" `
  -F "files=@data/test/injected/stop2_001.jpg" `
  -F "files=@data/test/injected/stop3_001.jpg" `
  -F "files=@data/test/injected/stop3_002.jpg" `
  -F "files=@data/test/injected/stop3_003.jpg" `
  -o output.json
```

### Test Data

The test data is created using [inject_metadata.py](tests/inject_metadata.py).

```bash
uv run python tests/inject_metadata.py
```

Injected test data is saved to `data/test/injected/`.

## Output

Visit `http://localhost:8000/docs` for interactive API docs.

Or read the schema in [schemas.py](app/schemas.py).
