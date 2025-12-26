from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import album, caption

app = FastAPI(
    title="Letra Album System",
    description="Letra Album System APIs",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(caption.router, prefix="/api/v1", tags=["caption"])
app.include_router(album.router, prefix="/api/v1", tags=["album"])


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy"}
