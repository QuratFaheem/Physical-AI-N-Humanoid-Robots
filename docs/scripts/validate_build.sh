#!/bin/bash
# Script to validate the book build process

set -e  # Exit on any error

echo "Starting book build validation..."

# Navigate to the docs directory
cd docs

# Install dependencies if not already installed
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Attempt to build the book
echo "Building the book..."
npm run build

if [ $? -eq 0 ]; then
    echo "✅ Book build successful!"
    echo "Build output is in the 'build' directory"
    exit 0
else
    echo "❌ Book build failed!"
    exit 1
fi