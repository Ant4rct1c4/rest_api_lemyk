import os
import asyncio

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase


MONGO_URL = os.getenv(
    "MONGO_URL",
    "mongodb://localhost:27017"
)

MONGO_DB_NAME = os.getenv(
    "MONGO_DB_NAME",
    "library_db"
)


mongo_client = AsyncIOMotorClient(MONGO_URL)
mongo_database = mongo_client[MONGO_DB_NAME]


async def init_db():
    for attempt in range(10):
        try:
            await mongo_client.admin.command("ping")
            await mongo_database["books"].create_index("id", unique=True)
            return
        except Exception:
            if attempt == 9:
                raise
            await asyncio.sleep(2)


async def close_db():
    mongo_client.close()


def get_database() -> AsyncIOMotorDatabase:
    return mongo_database