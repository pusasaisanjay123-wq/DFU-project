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

import urllib.request

@app.on_event("startup")
def on_startup():
    init_db()
    # Download models securely if missing
    os.makedirs("models", exist_ok=True)
    models = {
        "models/best_model.pth": os.getenv("MODEL_1_URL"),
        "models/best_model1.pth": os.getenv("MODEL_2_URL"),
        "models/best_tissue_model.pth": os.getenv("MODEL_3_URL"),
        "models/best_wagner_model.pth": os.getenv("MODEL_4_URL"),
    }
    for path, url in models.items():
        if url and not os.path.exists(path):
            print(f"Downloading {path}...")
            urllib.request.urlretrieve(url, path)

@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
