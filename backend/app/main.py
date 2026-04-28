from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .routes import ai, assets, cloud, graph, report, scan
from .services.config import POST_DIR, UPLOAD_DIR
from .services.database_service import init_db

app = FastAPI(
    title="SportShield API",
    description="AI media provenance and piracy detection graph for sports organizations.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

app.mount("/media", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
app.mount("/sample-media", StaticFiles(directory=str(POST_DIR)), name="sample_posts")

app.include_router(assets.router)
app.include_router(scan.router)
app.include_router(graph.router)
app.include_router(report.router)
app.include_router(ai.router)
app.include_router(cloud.router)


@app.get("/")
def root():
    return {
        "name": "SportShield",
        "status": "running",
        "ai_layers": ["Computer Vision AI Similarity Engine", "Google Gemini Evidence Analyst"],
        "cloud": "Google Cloud Run ready",
    }
