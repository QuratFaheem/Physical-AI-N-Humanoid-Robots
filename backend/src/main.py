from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Physical AI and Humanoid Robots - RAG Chatbot API",
    description="API for the RAG chatbot system integrated with the Physical AI book",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Physical AI and Humanoid Robots RAG Chatbot API"}

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "components": {
            "database": "not_connected",  # Will be updated based on actual connection
            "vector_store": "not_connected",  # Will be updated based on actual connection
            "llm_service": "not_connected"  # Will be updated based on actual connection
        }
    }

# Include API routes (to be implemented in separate modules)
# from .api import chat, session, index
# app.include_router(chat.router, prefix="/api")
# app.include_router(session.router, prefix="/api")
# app.include_router(index.router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("API_PORT", 8000)),
        reload=True
    )