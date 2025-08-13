# AI Image Generator - Production Ready

A production-ready FastAPI application that generates stunning images using OpenAI DALL-E 3 with enhanced prompt processing.

## Features

- **FastAPI Backend**: Modern, fast web framework
- **Enhanced Prompt Processing**: Automatic prompt enhancement for better image quality
- **Docker Deployment**: Containerized for easy deployment
- **Production Ready**: Never stops working, auto-restart, health monitoring
- **Persistent Logging**: All operations logged for monitoring
- **Retry Logic**: Automatic retry on failures
- **Health Checks**: Built-in health monitoring

## Quick Start

### 1. Setup Environment
```bash
# Copy production environment
cp .env.production .env

# Edit .env with your OpenAI API key
nano .env
```

### 2. Run Locally
```bash
pip install -r requirements.txt
python main.py
```

### 3. Deploy with Docker (Production)
```bash
./deploy.sh
```

## API Endpoints

- **Web Interface**: `http://localhost:8000`
- **FastAPI Docs**: `http://localhost:8000/docs`
- **Standard Image API (POST)**: `http://localhost:8000/api/generate-image`
- **Enhanced Image API (POST)**: `http://localhost:8000/api/generate-image-enhanced`
- **Health Check**: `http://localhost:8000/api/health`
- **API Info**: `http://localhost:8000/api/info`

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines. 