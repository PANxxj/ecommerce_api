from .models import Order, OrderItem, OrderPayment, OrderStatusHistory, OrderStatus
from typing import List, Dict, Optional, Any
from src.db.main import db
from motor.motor_asyncio import AsyncIOMotorCollection
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
from datetime import datetime
from pymongo.errors import DuplicateKeyError
import logging
from src.helper import model_fuctions

logger = logging.getLogger(__name__)


class OrderRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.orders
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        pass

    async def create_order(self, order_data: Dict[str, Any]) -> Order:
        """Create a new order"""
        try:
            now = datetime.utcnow()
            if "status_history" not in order_data:
                order_data["status_history"] = [
                    OrderStatusHistory(
                        status=OrderStatus.PENDING,
                        updated_at=now,
                        created_at=now,
                        updated_by=order_data.get("user_id", None),
                    )
                ]
            order_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(order_data)
            order_data["_id"] = result.inserted_id
            logger.info(f"Order created with ID: {result.inserted_id}")
            return Order(**order_data)
        except DuplicateKeyError:
            logger.warning(
                f"Attempt to create duplicate order with user ID: {order_data.get('user_id')}"
            )
            raise DuplicateError("order with this user already exists")
        except Exception as e:
            logger.error(f"Error creating order: {str(e)}")
            raise DatabaseError(f"Failed to create order: {str(e)}")

    async def get_order_by_id(self, order_id: str) -> Optional[Order]:
        """Get active order by user id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(order_id):
                raise NotFoundError
            result = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(order_id), "is_active": True}
            )
            if result:
                return Order(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving order for user {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve order: {str(e)}")

    async def update_order(
        self, order_id: str, order_data: Dict[str, Any]
    ) -> Optional[Order]:
        """update order by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(order_id):
                return None
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(order_id)},
                {"$set": order_data},
                return_document=True,
            )
            if result:
                return Order(**result)
            return None
        except Exception as e:
            logger.error(f"Error updating order {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to update order: {str(e)}")

    async def get_user_all_order(
        self, user_id: str, skip: int = 0, limit: int = 10
    ) -> Optional[List[Order]]:
        """get user's all order according to user_id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return None
            cursor = (
                self.collection.find(
                    {"user_id": model_fuctions.PyObjectId(user_id), "is_active": True}
                )
                .skip(skip)
                .limit(limit)
            )
            orders = await cursor.to_list(length=limit)
            return [Order(**order) for order in orders]
        except Exception as e:
            print(f"Error retrieving products by category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by category: {str(e)}")

    async def update_order_status(self, order_id: str, status: str) -> Optional[Order]:
        """update order status by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(order_id):
                return None
            now = datetime.utcnow()

            status_entry = OrderStatusHistory(
                status=OrderStatus(status),
                updated_at=now,
                created_at=now,
                updated_by=None,
            ).model_dump(by_alias=True)

            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(order_id)},
                {
                    "$push": {"status_history": status_entry},
                    "$set": {"updated_at": now, "status": status},
                },
                return_document=True,
            )

            if result:
                return Order(**result)
            return None
        except Exception as e:
            logger.error(f"Error order status updated : {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to updated order status: {str(e)}")

    async def delete_order(self, order_id: str) -> None:
        """Delete order by id"""
        try:
            if not model_fuctions.PyObjectId.validate(order_id):
                return False
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(order_id)},
                {"$set": {"is_active": False}},
                return_document=True,
            )
            if result:
                logger.info(f"order {order_id} deleted successfully")
                return True
            logger.warning(f"order {order_id} not found for deletion")
            return False
        except Exception as e:
            logger.error(f"Error deleting order {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete order: {str(e)}")


class OrderPaymentRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.orderpayments
        return self._collection
    
    
    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        pass
    
    async def create_order_payment(self,payment_data:Dict[str,any])->OrderPayment:
        """create order payment record"""
        try:
            now = datetime.utcnow()
            payment_data.update({"updated_at":now,"created_at":now})
            result = await self.collection.insert_one(payment_data)
            payment_data["_id"] = result.inserted_id
            return OrderPayment(**payment_data)
        except Exception as e:
            logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")
