from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.db.main import connect_to_mongodb,close_mongo_connection
from src.users.routes import user_router


@asynccontextmanager
async def lifespan(app:FastAPI):
    print("🛒 Starting up Ecommerce Platform")
    await connect_to_mongodb()
    yield
    print("🛒 Shutting down Ecommerce Platform")
    await close_mongo_connection()


version = "v1"
app = FastAPI(
    version=version,
    title='FastAPI with mongo',
    description="",
    lifespan=lifespan
)

app.include_router(
    user_router,
    prefix=f'/api/{version}/users',
    tags=['users']
)