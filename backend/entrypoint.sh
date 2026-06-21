#!/bin/bash
# Build executor image if it doesn't exist or is stale
IMAGE_NAME="code-problems-executor:latest"

echo "Checking if executor image exists..."
if ! docker image inspect "$IMAGE_NAME" > /dev/null 2>&1; then
    echo "Building executor image..."
    docker build -f executor/Dockerfile.executor -t "$IMAGE_NAME" .
    echo "Executor image built successfully"
else
    echo "Executor image already exists"
fi

# Continue with original command
exec "$@"
