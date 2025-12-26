These outputs was created by running this command:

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
