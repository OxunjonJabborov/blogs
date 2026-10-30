import logging
import os
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import UPLOAD_FOLDER, UPLOAD_URL
from routes.blogs import blogs_router
from routes.authors import authors_router


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.mount(UPLOAD_URL, StaticFiles(directory=UPLOAD_FOLDER), name="uploads")


@app.middleware("http")
async def log_request(request: Request, call_next):
    logger.info("Request: %s %s", request.method, request.url)
    start_time = time.time()
    response = await call_next(request)
    end_time = time.time()
    logger.info("Response: %s. Time: %.2fs", response.status_code, end_time - start_time)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(blogs_router)
app.include_router(authors_router)
