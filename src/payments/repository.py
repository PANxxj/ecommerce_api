from .models import Payment, PaymentRefund, PaymentWebhook, PaymentMethod, PaymentStatus, RefundStatus, PaymentProvider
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
from decimal import Decimal

logger = logging.getLogger(__name__)


class PaymentRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
    
    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """Convert string ID to PyObjectId"""
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId: {id_str}")

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.payments
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("payment_id", unique=True)
            await self.collection.create_index("order_id")
            await self.collection.create_index("user_id")
            await self.collection.create_index("transaction_id", unique=True)
            await self.collection.create_index("external_transaction_id", unique=True)
            await self.collection.create_index("payment_intent_id")
            await self.collection.create_index("gateway_payment_id")
            await self.collection.create_index("status")
            await self.collection.create_index("payment_method")
            await self.collection.create_index("payment_provider")
            await self.collection.create_index("created_at")
            await self.collection.create_index([("order_id", 1), ("status", 1)])
            await self.collection.create_index([("user_id", 1), ("created_at", -1)])
            logger.info("Payment indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating payment indexes: {str(e)}")
            raise DatabaseError(f"Failed to create payment indexes: {str(e)}")

    async def create_payment(self, payment_data: Dict[str, Any]) -> Payment:
        """Create a new payment"""
        try:
            now = datetime.utcnow()
            payment_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(payment_data)
            payment_data["_id"] = result.inserted_id
            logger.info(f"Payment created with ID: {result.inserted_id}")
            return Payment(**payment_data)
        except DuplicateKeyError as e:
            field = "transaction_id" if "transaction_id" in str(e) else "external_transaction_id"
            logger.warning(f"Attempt to create duplicate payment with {field}: {payment_data.get(field)}")
            raise DuplicateError(f"Payment with this {field} already exists")
        except Exception as e:
            logger.error(f"Error creating payment: {str(e)}")
            raise DatabaseError(f"Failed to create payment: {str(e)}")

    async def get_payment_by_id(self, payment_id: str) -> Optional[Payment]:
        """Get payment by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return None
            result = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(payment_id), "is_active": True}
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving payment {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payment: {str(e)}")

    async def get_payment_by_payment_id(self, payment_id: str) -> Optional[Payment]:
        """Get payment by payment_id field"""
        try:
            result = await self.collection.find_one(
                {"payment_id": payment_id, "is_active": True}
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving payment by payment_id {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payment: {str(e)}")

    async def get_payment_by_transaction_id(self, transaction_id: str) -> Optional[Payment]:
        """Get payment by transaction id"""
        try:
            result = await self.collection.find_one(
                {"transaction_id": transaction_id, "is_active": True}
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving payment by transaction {transaction_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payment: {str(e)}")

    async def get_payment_by_external_transaction_id(self, external_transaction_id: str) -> Optional[Payment]:
        """Get payment by external transaction id"""
        try:
            result = await self.collection.find_one(
                {"external_transaction_id": external_transaction_id, "is_active": True}
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving payment by external transaction {external_transaction_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payment: {str(e)}")

    async def get_payments_by_order(self, order_id: str) -> List[Payment]:
        """Get all payments for an order"""
        try:
            if not model_fuctions.PyObjectId.is_valid(order_id):
                return []
            cursor = self.collection.find(
                {"order_id": model_fuctions.PyObjectId(order_id), "is_active": True}
            ).sort("created_at", -1)
            payments = await cursor.to_list(length=None)
            return [Payment(**payment) for payment in payments]
        except Exception as e:
            logger.error(f"Error retrieving payments for order {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payments: {str(e)}")

    async def get_payments_by_user(self, user_id: str, limit: int = 20, skip: int = 0) -> List[Payment]:
        """Get payments by user with pagination"""
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return []
            cursor = self.collection.find(
                {"user_id": model_fuctions.PyObjectId(user_id), "is_active": True}
            ).sort("created_at", -1).skip(skip).limit(limit)
            payments = await cursor.to_list(length=limit)
            return [Payment(**payment) for payment in payments]
        except Exception as e:
            logger.error(f"Error retrieving payments for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payments: {str(e)}")

    async def get_payments_by_status(self, status: PaymentStatus, limit: int = 100, skip: int = 0) -> List[Payment]:
        """Get payments by status with pagination"""
        try:
            cursor = self.collection.find(
                {"status": status, "is_active": True}
            ).sort("created_at", -1).skip(skip).limit(limit)
            payments = await cursor.to_list(length=limit)
            return [Payment(**payment) for payment in payments]
        except Exception as e:
            logger.error(f"Error retrieving payments by status {status}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payments: {str(e)}")

    async def update_payment(self, payment_id: str, payment_data: Dict[str, Any]) -> Optional[Payment]:
        """Update payment by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return None
            payment_data["updated_at"] = datetime.utcnow()
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(payment_id)}, 
                {"$set": payment_data}, 
                return_document=True
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error updating payment {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to update payment: {str(e)}")

    async def update_payment_status(
        self, 
        payment_id: str, 
        status: PaymentStatus, 
        transaction_id: str = None, 
        processor_response: Dict = None
    ) -> Optional[Payment]:
        """Update payment status"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return None
            
            update_data = {"status": status, "updated_at": datetime.utcnow()}
            
            if status == PaymentStatus.COMPLETED:
                update_data["processed_at"] = datetime.utcnow()
            
            if transaction_id:
                update_data["external_transaction_id"] = transaction_id
            if processor_response:
                update_data["processor_response"] = processor_response
                
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(payment_id)}, 
                {"$set": update_data},
                return_document=True
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error updating payment status for {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to update payment status: {str(e)}")

    async def process_refund(
        self, 
        payment_id: str, 
        refund_amount: Decimal, 
        refund_reason: str = None, 
        refund_transaction_id: str = None
    ) -> Optional[Payment]:
        """Process payment refund"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return None
            
            update_data = {
                "refunded_amount": refund_amount,
                "refunded_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            # Determine new status based on refund amount
            payment = await self.get_payment_by_id(payment_id)
            if payment:
                if refund_amount >= payment.amount:
                    update_data["status"] = PaymentStatus.REFUNDED
                else:
                    update_data["status"] = PaymentStatus.PARTIALLY_REFUNDED
            
            if refund_reason:
                update_data["refund_reason"] = refund_reason
            if refund_transaction_id:
                update_data["refund_transaction_id"] = refund_transaction_id
                
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(payment_id)}, 
                {"$set": update_data},
                return_document=True
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error processing refund for payment {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to process refund: {str(e)}")

    async def increment_payment_attempts(self, payment_id: str) -> bool:
        """Increment payment attempt count"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return False
            
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(payment_id)}, 
                {
                    "$inc": {"payment_attempts": 1},
                    "$set": {"updated_at": datetime.utcnow()}
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error incrementing attempts for payment {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to increment payment attempts: {str(e)}")

    async def mark_payment_failed(self, payment_id: str, failure_reason: str, failure_code: str = None) -> Optional[Payment]:
        """Mark payment as failed"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return None
            
            update_data = {
                "status": PaymentStatus.FAILED,
                "failure_reason": failure_reason,
                "updated_at": datetime.utcnow()
            }
            if failure_code:
                update_data["failure_code"] = failure_code
                
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(payment_id)}, 
                {"$set": update_data},
                return_document=True
            )
            if result:
                return Payment(**result)
            return None
        except Exception as e:
            logger.error(f"Error marking payment failed {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to mark payment as failed: {str(e)}")


class PaymentRefundRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
    
    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """Convert string ID to PyObjectId"""
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId: {id_str}")

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.payment_refunds
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("refund_id", unique=True)
            await self.collection.create_index("payment_id")
            await self.collection.create_index("order_id")
            await self.collection.create_index("user_id")
            await self.collection.create_index("status")
            await self.collection.create_index("external_refund_id", unique=True)
            await self.collection.create_index("created_at")
            await self.collection.create_index([("payment_id", 1), ("status", 1)])
            logger.info("PaymentRefund indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating payment refund indexes: {str(e)}")
            raise DatabaseError(f"Failed to create payment refund indexes: {str(e)}")

    async def create_refund(self, refund_data: Dict[str, Any]) -> PaymentRefund:
        """Create a new refund"""
        try:
            now = datetime.utcnow()
            refund_data.update({"created_at": now, "updated_at": now, "requested_at": now})
            result = await self.collection.insert_one(refund_data)
            refund_data["_id"] = result.inserted_id
            logger.info(f"Payment refund created with ID: {result.inserted_id}")
            return PaymentRefund(**refund_data)
        except DuplicateKeyError:
            logger.warning(f"Attempt to create duplicate refund: {refund_data.get('external_refund_id')}")
            raise DuplicateError("Refund with this external ID already exists")
        except Exception as e:
            logger.error(f"Error creating refund: {str(e)}")
            raise DatabaseError(f"Failed to create refund: {str(e)}")

    async def get_refund_by_id(self, refund_id: str) -> Optional[PaymentRefund]:
        """Get refund by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(refund_id):
                return None
            result = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(refund_id), "is_active": True}
            )
            if result:
                return PaymentRefund(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving refund {refund_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve refund: {str(e)}")

    async def get_refunds_by_payment(self, payment_id: str) -> List[PaymentRefund]:
        """Get refunds for a payment"""
        try:
            if not model_fuctions.PyObjectId.is_valid(payment_id):
                return []
            cursor = self.collection.find(
                {"payment_id": model_fuctions.PyObjectId(payment_id), "is_active": True}
            ).sort("created_at", -1)
            refunds = await cursor.to_list(length=None)
            return [PaymentRefund(**refund) for refund in refunds]
        except Exception as e:
            logger.error(f"Error retrieving refunds for payment {payment_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve refunds: {str(e)}")

    async def update_refund_status(self, refund_id: str, status: RefundStatus, external_refund_id: str = None) -> Optional[PaymentRefund]:
        """Update refund status"""
        try:
            if not model_fuctions.PyObjectId.is_valid(refund_id):
                return None
            
            update_data = {"status": status, "updated_at": datetime.utcnow()}
            
            if status == RefundStatus.PROCESSING:
                update_data["processed_at"] = datetime.utcnow()
            elif status == RefundStatus.COMPLETED:
                update_data["completed_at"] = datetime.utcnow()
            
            if external_refund_id:
                update_data["external_refund_id"] = external_refund_id
                
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(refund_id)}, 
                {"$set": update_data},
                return_document=True
            )
            if result:
                return PaymentRefund(**result)
            return None
        except Exception as e:
            logger.error(f"Error updating refund status for {refund_id}: {str(e)}")
            raise DatabaseError(f"Failed to update refund status: {str(e)}")


class PaymentWebhookRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
    
    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """Convert string ID to PyObjectId"""
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId: {id_str}")

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.payment_webhooks
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("webhook_id", unique=True)
            await self.collection.create_index("event_id", unique=True)
            await self.collection.create_index("payment_provider")
            await self.collection.create_index("event_type")
            await self.collection.create_index("processed")
            await self.collection.create_index("created_at")
            await self.collection.create_index("payment_id")
            await self.collection.create_index("order_id")
            logger.info("PaymentWebhook indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating payment webhook indexes: {str(e)}")
            raise DatabaseError(f"Failed to create payment webhook indexes: {str(e)}")

    async def create_webhook(self, webhook_data: Dict[str, Any]) -> PaymentWebhook:
        """Create a new webhook record"""
        try:
            now = datetime.utcnow()
            webhook_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(webhook_data)
            webhook_data["_id"] = result.inserted_id
            logger.info(f"Payment webhook created with ID: {result.inserted_id}")
            return PaymentWebhook(**webhook_data)
        except DuplicateKeyError:
            logger.warning(f"Attempt to create duplicate webhook: {webhook_data.get('event_id')}")
            raise DuplicateError("Webhook with this event ID already exists")
        except Exception as e:
            logger.error(f"Error creating webhook: {str(e)}")
            raise DatabaseError(f"Failed to create webhook: {str(e)}")

    async def mark_webhook_processed(self, webhook_id: str, payment_id: str = None, order_id: str = None) -> Optional[PaymentWebhook]:
        """Mark webhook as processed"""
        try:
            if not model_fuctions.PyObjectId.is_valid(webhook_id):
                return None
            
            update_data = {
                "processed": True,
                "processed_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            if payment_id and model_fuctions.PyObjectId.is_valid(payment_id):
                update_data["payment_id"] = model_fuctions.PyObjectId(payment_id)
            if order_id and model_fuctions.PyObjectId.is_valid(order_id):
                update_data["order_id"] = model_fuctions.PyObjectId(order_id)
                
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(webhook_id)}, 
                {"$set": update_data},
                return_document=True
            )
            if result:
                return PaymentWebhook(**result)
            return None
        except Exception as e:
            logger.error(f"Error marking webhook processed {webhook_id}: {str(e)}")
            raise DatabaseError(f"Failed to mark webhook as processed: {str(e)}")

    async def get_unprocessed_webhooks(self, limit: int = 50) -> List[PaymentWebhook]:
        """Get unprocessed webhooks"""
        try:
            cursor = self.collection.find(
                {"processed": False, "retry_count": {"$lt": "$max_retries"}}
            ).sort("created_at", 1).limit(limit)
            webhooks = await cursor.to_list(length=limit)
            return [PaymentWebhook(**webhook) for webhook in webhooks]
        except Exception as e:
            logger.error(f"Error retrieving unprocessed webhooks: {str(e)}")
            raise DatabaseError(f"Failed to retrieve unprocessed webhooks: {str(e)}")


class SavedPaymentMethodRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
    
    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """Convert string ID to PyObjectId"""
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId: {id_str}")

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.saved_payment_methods
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("method_id", unique=True)
            await self.collection.create_index("user_id")
            await self.collection.create_index("provider_method_id", unique=True)
            await self.collection.create_index("provider")
            await self.collection.create_index("is_default")
            await self.collection.create_index("created_at")
            await self.collection.create_index([("user_id", 1), ("is_default", 1)])
            logger.info("SavedPaymentMethod indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating saved payment method indexes: {str(e)}")
            raise DatabaseError(f"Failed to create saved payment method indexes: {str(e)}")

    async def create_payment_method(self, method_data: Dict[str, Any]) -> PaymentMethod:
        """Create a new saved payment method"""
        try:
            now = datetime.utcnow()
            method_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(method_data)
            method_data["_id"] = result.inserted_id
            logger.info(f"Saved payment method created with ID: {result.inserted_id}")
            return PaymentMethod(**method_data)
        except DuplicateKeyError:
            logger.warning(f"Attempt to create duplicate payment method: {method_data.get('provider_method_id')}")
            raise DuplicateError("Payment method with this provider ID already exists")
        except Exception as e:
            logger.error(f"Error creating saved payment method: {str(e)}")
            raise DatabaseError(f"Failed to create saved payment method: {str(e)}")

    async def get_payment_methods_by_user(self, user_id: str) -> List[PaymentMethod]:
        """Get saved payment methods for a user"""
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return []
            cursor = self.collection.find(
                {"user_id": model_fuctions.PyObjectId(user_id), "is_active": True}
            ).sort([("is_default", -1), ("created_at", -1)])
            methods = await cursor.to_list(length=None)
            return [PaymentMethod(**method) for method in methods]
        except Exception as e:
            logger.error(f"Error retrieving payment methods for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve payment methods: {str(e)}")

    async def get_default_payment_method(self, user_id: str) -> Optional[PaymentMethod]:
        """Get user's default payment method"""
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return None
            result = await self.collection.find_one(
                {"user_id": model_fuctions.PyObjectId(user_id), "is_default": True, "is_active": True}
            )
            if result:
                return PaymentMethod(**result)
            return None
        except Exception as e:
            logger.error(f"Error retrieving default payment method for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve default payment method: {str(e)}")

    async def set_default_payment_method(self, user_id: str, method_id: str) -> bool:
        """Set a payment method as default for a user"""
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id) or not model_fuctions.PyObjectId.is_valid(method_id):
                return False
            
            # First, unset all existing default methods for the user
            await self.collection.update_many(
                {"user_id": model_fuctions.PyObjectId(user_id), "is_default": True},
                {"$set": {"is_default": False, "updated_at": datetime.utcnow()}}
            )
            
            # Then set the new default
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(method_id), "user_id": model_fuctions.PyObjectId(user_id)},
                {"$set": {"is_default": True, "updated_at": datetime.utcnow()}}
            )
            
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error setting default payment method {method_id} for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to set default payment method: {str(e)}")