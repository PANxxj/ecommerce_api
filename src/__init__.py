from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.db.main import connect_to_mongodb,close_mongo_connection
from src.users.routes import user_router
from src.cart.routes import cart_router
from src.masters.routes import masters_router
from src.products.routes import product_router
from src.orders.routes import order_router
from src.payments.routes import payment_router
from src.logging_config import setup_logging
import logging


@asynccontextmanager
async def lifespan(app:FastAPI):
    setup_logging()
    logging.info("🛒 Starting up Ecommerce Platform")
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

app.include_router(
    cart_router,
    prefix=f'/api/{version}/cart',
    tags=['cart']
)

app.include_router(
    masters_router,
    prefix=f'/api/{version}/masters',
    # tags=["categories", "sub-categories"]
)

app.include_router(
    product_router,
    prefix=f'/api/{version}/products',
    # tags=['products',"products variants"]
)

app.include_router(
    order_router,
    prefix=f'/api/{version}/orders',
    tags=['orders']
)

app.include_router(
    payment_router,
    prefix=f'/api/{version}/payments',
    tags=['payments']
)