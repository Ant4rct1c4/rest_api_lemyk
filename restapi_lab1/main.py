import os

from fastapi import FastAPI

from api.books import router as books_router
from database import init_db


app = FastAPI(
    title="Library API Lab 2",
    description="REST API for library with PostgreSQL, SQLAlchemy and Docker",
    version="2.0.0"
)


@app.on_event("startup")
async def on_startup():
    if os.getenv("TESTING") != "1":
        await init_db()


app.include_router(books_router)


@app.get("/")
async def root():
    return {"message": "Library API Lab 2 is running"}