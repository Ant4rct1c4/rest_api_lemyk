import os

from fastapi import FastAPI

from api.books import router as books_router
from database import init_db, close_db


app = FastAPI(
    title="Library API Lab 4",
    description="REST API for library with FastAPI, MongoDB and Limit-Offset pagination",
    version="4.0.0"
)


@app.on_event("startup")
async def on_startup():
    if os.getenv("TESTING") != "1":
        await init_db()


@app.on_event("shutdown")
async def on_shutdown():
    if os.getenv("TESTING") != "1":
        await close_db()


app.include_router(books_router)


@app.get("/")
async def root():
    return {"message": "Library API Lab 4 is running"}