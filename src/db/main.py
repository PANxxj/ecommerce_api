from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from src.config import Config


class MongoDB:
    client: AsyncIOMotorClient = None
    database: AsyncIOMotorDatabase = None


db = MongoDB()


async def connect_to_mongodb():
    db.client = AsyncIOMotorClient(
        Config.MONGODB_URI,
        maxPoolSize=100,  # Optimal for high concurrency
        minPoolSize=10,  # Min number of connections to keep open
        # maxIdleTimeMS=60000,
    )
    # db.database = db.client["Cluster0"]
    db.database = db.client["mongo_practice_v1"]


async def close_mongo_connection():
    db.client.close()
