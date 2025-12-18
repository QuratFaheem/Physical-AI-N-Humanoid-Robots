# Physical AI and Humanoid Robots — Embodied Intelligence in the Physical World

This project combines a comprehensive technical book about Physical AI and Humanoid Robotics with an embedded RAG (Retrieval-Augmented Generation) chatbot that answers questions about the book's content. The implementation follows a 13-week quarter system with parallel tracks for content creation, simulation environments, and RAG functionality.

## Table of Contents
- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Environment Setup](#environment-setup)
- [Deployment](#deployment)
- [Development](#development)
- [Troubleshooting](#troubleshooting)

## Project Overview

This project implements:
- A Docusaurus-based technical book on Physical AI and Humanoid Robotics
- A RAG chatbot system that answers questions about the book
- ROS 2 integration for humanoid robot control
- Gazebo simulation environments
- Vision-Language-Action (VLA) pipeline

## Architecture

The project is structured into these components:
- `docs/` - Docusaurus-based book content and website
- `backend/` - FastAPI backend for RAG system
- `simulation/` - ROS 2 packages and Gazebo environments
- `infra/` - Infrastructure as code and deployment configurations

## Prerequisites

### Local Development
- Git
- Node.js (for book development)
- Python 3.11+ (for backend development)
- Docker and Docker Compose (optional, for containerized development)

### Cloud Services (for full RAG functionality)
- OpenAI API key
- Qdrant Cloud account (for vector database)
- Neon Postgres account (for metadata storage)

### For ROS/Simulation
- Ubuntu 22.04 LTS
- ROS 2 Humble Hawksbill
- Gazebo simulation environment
- NVIDIA RTX-class GPU for Isaac components

## Quick Start

To run the book locally:

1. Clone the repository:
```bash
git clone [your-repo-url]
cd Physical-ai-and-humanoid-robots
```

2. Navigate to the docs directory and install dependencies:
```bash
cd docs
npm install
```

3. Start the development server:
```bash
npm start
```

4. Access the book at: http://localhost:3000

To run the backend (optional):
1. Navigate to the backend directory and set up the environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Create your environment file:
```bash
cp .env.example .env
# Edit .env to add your API keys
```

3. Start the backend server:
```bash
uvicorn src.main:app --reload
```

4. Access the RAG API at: http://localhost:8000

## Environment Setup

### For Local Development

1. Install Node.js (v18+) and Python (v3.11+)
2. Install ROS 2 Humble if working with simulation components
3. Install dependencies:
   ```bash
   # For the book
   cd docs
   npm install

   # For the backend
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your values
   ```

## Deployment

### GitHub Pages (Recommended for Book)

The book can be deployed to GitHub Pages:

1. Push your code to a GitHub repository
2. In your repository settings, set the source to the `gh-pages` branch
3. The GitHub Actions workflow will automatically build and deploy the book

### Vercel (Recommended for Book)

The book can also be deployed to Vercel:

1. Push your code to a GitHub repository
2. Connect your repository to Vercel
3. Set the build command to `cd docs && npm install && npm run build`
4. Set the output directory to `docs/build`
5. The site will automatically deploy and rebuild on changes

### Production Deployment

For production deployment of the backend services, consider:

1. Using a cloud provider (AWS, GCP, Azure) to host the services
2. Using managed services for Postgres and Qdrant
3. Implementing proper logging and monitoring
4. Setting up SSL termination and security measures

## Development

### Adding Book Content

1. Create new markdown files in `docs/docs/partX-[section]/`
2. Add the new files to `docs/sidebars.js`
3. Test locally with `cd docs && npm start`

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

**Book doesn't start correctly:**
- Verify Node.js version is 18+
- Check that all dependencies are installed: `cd docs && npm install`
- Make sure you're running the command from the docs directory: `npm start`

**Backend can't connect to databases:**
- Check that environment variables are properly set in the .env file
- Verify database connection settings and credentials

**Book doesn't build correctly:**
- Verify Node.js version is 18+
- Check that all dependencies are installed: `cd docs && npm install`
- Ensure there are no syntax errors in the documentation files

### Getting Help

If you encounter issues:
1. Check the logs in your terminal where you started the services
2. Verify your environment variables are set correctly
3. Ensure all prerequisites are met
4. Consult the documentation in `docs/`

## Contributing

We welcome contributions to this project! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the terms specified in the LICENSE file.