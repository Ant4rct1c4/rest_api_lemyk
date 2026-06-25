import os

from fastapi import FastAPI

from api.books import router as books_router
from database import init_db


app = FastAPI(
    title="Library API Lab 3",
    description="REST API for library with PostgreSQL, SQLAlchemy, Docker and Cursor Pagination",
    version="3.0.0"
)

@app.on_event("startup")
async def on_startup():
    if os.getenv("TESTING") != "1":
        await init_db()


app.include_router(books_router)


@app.get("/")
async def root():
    return {"message": "Library API Lab 3 is running"}