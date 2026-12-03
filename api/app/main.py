from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.horoscope import router as horoscope_router

app = FastAPI(
    title="Horoscope API",
    description="Daily horoscope generation and delivery API.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5176"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(horoscope_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "ok"}