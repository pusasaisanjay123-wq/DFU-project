from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .models import init_db
from .routers import auth_router, visits_router, messages_router, ws_router, admin_router

app = FastAPI(title="DFU Clinical Platform")

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8010,http://127.0.0.1:8010").split(",")
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS,
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(auth_router.router)
app.include_router(visits_router.router)
app.include_router(messages_router.router)
app.include_router(ws_router.router)
app.include_router(admin_router.router)

import os
import gdown
from .models import init_db

@app.on_event("startup")
def on_startup():
    init_db()
    
    # Create models directory if it doesn't exist
    os.makedirs("models", exist_ok=True)
    
    # Map model target paths to their Environment Variable URLs
    models = {
        "models/best_model.pth": os.getenv("MODEL_1_URL"),
        "models/best_model1.pth": os.getenv("MODEL_2_URL"),
        "models/best_tissue_model.pth": os.getenv("MODEL_3_URL"),
        "models/best_wagner_model.pth": os.getenv("MODEL_4_URL"),
    }
    
    for dest_path, url in models.items():
        if url and not os.path.exists(dest_path):
            print(f"Downloading {dest_path} via gdown...")
            # gdown automatically handles Google Drive links >100MB
            gdown.download(url, dest_path, quiet=False, fuzzy=True)

@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
