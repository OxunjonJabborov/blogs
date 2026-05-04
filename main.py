import os
import time 

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from api import api_router
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Database va modellarni chaqiramiz
from database import engine
from models import Base

# Lifespan - dastur ishga tushganda bajariladigan qism
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Dastur yonganda jadvallarni bazada tekshiradi va yaratadi
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Dastur o'chganda bajariladigan amallar (ixtiyoriy)

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def log_request(request: Request, call_next):
    print(f"Request: {request.method} {request.url}")
    start_time = time.time()
    response = await call_next(request)
    end_time = time.time()
    print(f"Response: {response.status_code}. Time: {end_time - start_time: .2f}s")
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.mount("/static", StaticFiles(directory="uploads"), name="static")