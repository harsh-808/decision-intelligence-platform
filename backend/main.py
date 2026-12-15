
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.datasets import router as datasets_router
from backend.api.analytics import router as analytics_router
from backend.api.ai import router as ai_router
from backend.api.ml import router as ml_router
from backend.api.optimization import router as optimization_router
from backend.api.agent import router as agent_router


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="Decision Intelligence Platform",
    description="An AI-powered analytics and decision support platform",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://decision-intelligence-platform-sigma.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(datasets_router)
app.include_router(analytics_router)
app.include_router(ai_router)
app.include_router(ml_router)
app.include_router(optimization_router)
app.include_router(agent_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to the Decision Intelligence Platform",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
