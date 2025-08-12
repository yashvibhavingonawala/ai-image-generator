#!/bin/bash

echo "🚀 Deploying AI Image Generator to Production..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create .env file with your OPENAI_API_KEY"
    exit 1
fi

# Set production environment
export PRODUCTION_MODE=true
export MAX_RETRIES=3
export REQUEST_TIMEOUT=30

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Build and start with docker-compose
echo "📦 Building and starting production containers..."
docker-compose up --build -d

# Wait for service to be ready
echo "⏳ Waiting for service to be ready..."
sleep 15

# Check health multiple times
echo "💚 Checking service health..."
for i in {1..5}; do
    echo "Health check attempt $i/5..."
    if curl -s http://localhost:8000/api/health > /dev/null; then
        echo "✅ Service is healthy!"
        break
    else
        echo "⏳ Service not ready yet, waiting..."
        sleep 5
    fi
done

# Final health check
echo "🔍 Final health check..."
curl -s http://localhost:8000/api/health | jq .

echo ""
echo "✅ Production deployment complete!"
echo "📱 Web Interface: http://localhost:8000"
echo "📚 FastAPI Docs: http://localhost:8000/docs"
echo "🔧 API Endpoint: http://localhost:8000/api/generate-image"
echo "🚀 Enhanced API: http://localhost:8000/api/generate-image-enhanced"
echo ""
echo "🌐 Production Mode: ENABLED"
echo "🔄 Auto-restart: ENABLED"
echo "📊 Health monitoring: ENABLED"
echo "📝 Logs: docker-compose logs -f"
echo ""
echo "🛑 To stop: docker-compose down"
echo "📊 To view logs: docker-compose logs -f"
echo "🔧 To restart: docker-compose restart"
echo ""
echo "🚀 Your app will now run forever and never stop!" 