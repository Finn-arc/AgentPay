from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import r
from app.core.config import FRONTEND_ORIGIN
from app.db.database import init_db

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(
    title="AgentPay API",
    version="1.0.0",
    description="Policy-enforced autonomous agent-to-agent purchasing prototype",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(r)

@app.get("/")
def root():
    return {"name": "AgentPay", "docs": "/docs", "health": "/health"}
