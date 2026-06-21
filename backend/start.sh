#!/bin/bash
# Build and run the entire MVP locally

set -e

echo "🚀 LeetCode Platform MVP - Quick Start"
echo "======================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

echo "✅ Docker found"

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Install: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker Compose found"

echo ""
echo "📦 Building and starting services..."
docker-compose up --build

echo ""
echo "✅ All services started successfully!"
echo ""
echo "🌐 API is running at: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "🗄️ PostgreSQL: localhost:5432"
echo "📮 Redis: localhost:6379"
echo ""
echo "📝 Next steps:"
echo "  1. Open another terminal"
echo "  2. Test the API (see QUICKSTART.md for examples)"
echo "  3. Press Ctrl+C here to stop services"
