from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.routers.destinations import router as destinations_router
from app.routers.onboarding import router as onboarding_router
from app.routers.profiles import router as profiles_router
from app.routers.recommendations import router as recommendations_router

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Asystent Podróży AI")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(profiles_router)
app.include_router(destinations_router)
app.include_router(onboarding_router)
app.include_router(recommendations_router)

@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
