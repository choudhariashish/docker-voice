# Whisper STT REST API

Local Speech-to-Text REST API using OpenAI's Whisper in Docker.

## Features

- 🎤 Speech-to-Text using Whisper (faster-whisper implementation)
- 🌐 REST API with FastAPI
- 🐳 Dockerized for easy deployment
- 📝 Multiple response formats (text, JSON, verbose)
- 🌍 Auto language detection or specify language
- 📊 Interactive API documentation at `/docs`

## Prerequisites

1. Install Docker tools:
   ```bash
   chmod +x install_docker_tools.sh
   ./install_docker_tools.sh
   ```

2. After installation, logout and login, or run:
   ```bash
   newgrp docker
   ```

## Quick Start

1. **Build and start the API server:**
   ```bash
   docker compose up -d
   ```

2. **Check if it's running:**
   ```bash
   curl http://localhost:8000/health
   ```

3. **View interactive API docs:**
   Open your browser: http://localhost:8000/docs

## API Endpoints

### 1. Health Check
```bash
GET http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "current_model": "base"
}
```

### 2. Transcribe Audio
```bash
POST http://localhost:8000/transcribe
```

**Parameters:**
- `file` (required): Audio file (MP3, WAV, M4A, FLAC, etc.)
- `model_size` (optional): Model size - `tiny`, `base`, `small`, `medium`, `large` (default: `base`)
- `language` (optional): Language code - `en`, `es`, `fr`, etc. (default: auto-detect)
- `response_format` (optional): `text`, `json`, `verbose_json` (default: `text`)

## Usage Examples

### Using curl

**Basic transcription:**
```bash
curl -X POST http://localhost:8000/transcribe \
  -F "file=@audio.mp3"
```

Response:
```json
{"text": "This is the transcribed text from your audio."}
```

**With model size and language:**
```bash
curl -X POST http://localhost:8000/transcribe \
  -F "file=@audio.mp3" \
  -F "model_size=small" \
  -F "language=en"
```

**Verbose JSON response with timestamps:**
```bash
curl -X POST http://localhost:8000/transcribe \
  -F "file=@audio.mp3" \
  -F "response_format=verbose_json"
```

Response:
```json
{
  "text": "Full transcription here.",
  "segments": [
    {"start": 0.0, "end": 2.5, "text": "First segment"},
    {"start": 2.5, "end": 5.0, "text": "Second segment"}
  ],
  "language": "en",
  "language_probability": 0.98,
  "duration": 5.0,
  "model": "base"
}
```

### Using the test script

```bash
# Make it executable
chmod +x test_api.sh

# Check health
./test_api.sh health

# Transcribe audio
./test_api.sh transcribe audio.mp3

# With specific model
./test_api.sh transcribe audio.mp3 small

# With model and language
./test_api.sh transcribe audio.mp3 base en
```

### Using Python

```python
import requests

# Transcribe audio
with open('audio.mp3', 'rb') as f:
    files = {'file': f}
    data = {
        'model_size': 'base',
        'language': 'en',
        'response_format': 'json'
    }
    response = requests.post('http://localhost:8000/transcribe', files=files, data=data)
    result = response.json()
    print(result['text'])
```

### Using JavaScript/Node.js

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('file', fs.createReadStream('audio.mp3'));
form.append('model_size', 'base');
form.append('response_format', 'json');

axios.post('http://localhost:8000/transcribe', form, {
  headers: form.getHeaders()
})
.then(response => {
  console.log(response.data.text);
})
.catch(error => {
  console.error(error);
});
```

## Model Sizes

| Model  | Size   | Speed    | Accuracy | Use Case                    |
|--------|--------|----------|----------|-----------------------------|
| tiny   | ~75MB  | Fastest  | Basic    | Quick tests, real-time      |
| base   | ~145MB | Fast     | Good     | **Default** - Best balance  |
| small  | ~488MB | Medium   | Better   | Production quality          |
| medium | ~1.5GB | Slow     | High     | High accuracy needed        |
| large  | ~3GB   | Slowest  | Best     | Maximum accuracy (GPU rec.) |

## Supported Audio Formats

MP3, WAV, M4A, FLAC, OGG, WebM, and any format supported by ffmpeg

## Docker Commands

```bash
# Start the API server
docker compose up -d

# View logs
docker compose logs -f

# Stop the server
docker compose down

# Rebuild after changes
docker compose up -d --build

# Check if container is running
docker ps
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test endpoints directly from your browser.

## Development

### Hot Reload

The `app.py` file is mounted as a volume, so changes will be reflected automatically. To reload:

```bash
docker compose restart
```

### Changing Default Model

Edit `app.py` and change:
```python
load_model("base")  # Change to "small", "medium", etc.
```

## Troubleshooting

**Port already in use:**
```bash
# Change port in docker-compose.yml
ports:
  - "8080:8000"  # Use 8080 instead
```

**Model download is slow:**
- First run downloads the model (~145MB for base)
- Subsequent runs use cached model

**Out of memory:**
- Use smaller model (`tiny` or `base`)
- Reduce concurrent requests

**API not responding:**
```bash
# Check logs
docker compose logs -f

# Restart container
docker compose restart
```

## Architecture

```
┌─────────────┐
│   Client    │
│ (curl/app)  │
└──────┬──────┘
       │ HTTP POST /transcribe
       ▼
┌─────────────────────────┐
│   Docker Container      │
│  ┌──────────────────┐   │
│  │   FastAPI App    │   │
│  │   (port 8000)    │   │
│  └────────┬─────────┘   │
│           │             │
│  ┌────────▼─────────┐   │
│  │ Whisper Model    │   │
│  │ (faster-whisper) │   │
│  └──────────────────┘   │
└─────────────────────────┘
```

## Performance Tips

1. **Use appropriate model size** - Start with `base`, upgrade if needed
2. **Specify language** - Faster than auto-detection
3. **Use `text` format** - Smallest response size
4. **Keep container running** - Model stays loaded in memory

## License

This project uses OpenAI's Whisper model. See [OpenAI Whisper](https://github.com/openai/whisper) for license details.
