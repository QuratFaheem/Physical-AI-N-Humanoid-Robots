# Quickstart Guide: Physical AI and Humanoid Robots Project

## Overview
This guide will help you set up the development environment for the Physical AI and Humanoid Robots book project, including all components: book content, RAG chatbot, and simulation environments.

## Prerequisites

### System Requirements
- Operating System: Ubuntu 22.04 LTS (recommended) or Windows 10/11 with WSL2
- RAM: 16GB minimum, 32GB recommended
- Storage: 50GB free space
- GPU: NVIDIA RTX series (for simulation and Isaac components), or cloud access
- Architecture: x86_64

### Software Requirements
- Git (`git --version` >= 2.30)
- Node.js (`node --version` >= 18.0) and npm (`npm --version` >= 8.0)
- Python (`python3 --version` >= 3.11)
- Docker (`docker --version` >= 20.10) and Docker Compose (`docker-compose --version` >= 1.29)
- ROS 2 Humble Hawksbill (`ros2 --version` >= humble)
- CUDA-compatible GPU drivers (for simulation and Isaac components)

## Initial Setup

### 1. Clone the Repository
```bash
git clone https://github.com/[your-org]/physical-ai-and-humanoid-robots.git
cd physical-ai-and-humanoid-robots
```

### 2. Set Up the Book (Docusaurus) Environment
```bash
cd docs
npm install
```

Test the book locally:
```bash
npm start
```
Your book should now be running at http://localhost:3000. Stop with Ctrl+C.

### 3. Set Up the Backend (RAG System)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Create a `.env` file in the `backend` directory:
```bash
cp .env.example .env
```

Edit `.env` with your specific configuration:
```env
OPENAI_API_KEY=your_openai_api_key
QDRANT_API_KEY=your_qdrant_cloud_api_key
NEON_DATABASE_URL=your_neon_postgres_connection_string
```

## Running the Components

### 1. Running the Book Locally
In the `docs` directory:
```bash
npm start
```

### 2. Running the Backend Server
In the `backend` directory:
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
cd src
python main.py  # or uvicorn main:app --reload
```

### 3. Running the Simulation Environment
First, source your ROS 2 environment:
```bash
source /opt/ros/humble/setup.bash
source install/setup.bash  # if you built the workspace
```

To run a simulation:
```bash
cd simulation
source install/setup.bash
ros2 launch [package_name] [launch_file].py
```

## Testing the Full System

### 1. Test the Book Build
```bash
cd docs
npm run build
```

### 2. Test the Backend
```bash
cd backend
source venv/bin/activate
python -m pytest tests/
```

### 3. Test the RAG System
Run the backend and test the endpoints:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is Physical AI?", "session_id": "test-session"}'
```

### 4. Integration Test
1. Start the book: `cd docs && npm start`
2. Start the backend: `cd backend && python -m src.main`
3. Verify the RAG chatbot appears on the book pages and can answer questions

## Development Workflow

### Adding Book Content
1. Create a new markdown file in `docs/docs/partX-[section]/`
2. Add it to the sidebar in `docs/sidebars.js`
3. Update the content following Docusaurus markdown format

### Adding Backend Features
1. Create new endpoints in `backend/src/api/`
2. Implement the logic in `backend/src/services/`
3. Add tests in `backend/tests/`
4. Update the OpenAPI documentation

### Adding Simulation Features
1. Create a new ROS 2 package in `simulation/src/`
2. Implement your nodes using rclpy
3. Create launch files in `simulation/launch/`
4. Test with Gazebo simulation

## Troubleshooting

### Common Issues

**Docusaurus build fails with "command not found":**
- Make sure Node.js and npm are properly installed
- Run `npm install` in the docs directory

**ROS 2 packages not found:**
- Ensure ROS 2 Humble is sourced: `source /opt/ros/humble/setup.bash`
- Build the workspace: `cd simulation && colcon build`

**Backend dependencies not installing:**
- Make sure Python 3.11+ is installed and active
- Create and activate a virtual environment before installing

**Simulation not starting:**
- Verify you have a compatible GPU with updated drivers
- Check that Gazebo is properly installed
- Ensure your robot model files are in the correct location

## Next Steps
- Review the detailed documentation for each component
- Follow the book's curriculum from Part I: Foundations of Physical AI
- Explore the simulation examples in the `simulation` directory
- Try asking questions through the RAG chatbot once the backend is running