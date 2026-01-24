from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import endpoints

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Privacy-focused metadata scrubber API. RAM-only processing.",
    version="1.0.0"
)

# CORS Configuration
# Allow the Next.js frontend to access the API
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://exifarmour.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(endpoints.router, prefix=settings.API_V1_STR)

@app.get("/")
def health_check():
    return {"status": "ok", "service": "ExifArmor Backend"}
