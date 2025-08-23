from bson import ObjectId
from functools import wraps
from typing import Callable, Any
from pydantic_core import core_schema
from pydantic import GetJsonSchemaHandler,BaseModel
from pydantic.json_schema import JsonSchemaValue

class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type, _handler) -> core_schema.CoreSchema:
        return core_schema.no_info_plain_validator_function(cls.validate)

    # @classmethod
    # def validate(cls, v: Any) -> ObjectId:
    #     if not ObjectId.is_valid(v):
    #         raise ValueError("Invalid ObjectId")
    #     return ObjectId(v)
    
    
    @classmethod
    def validate(cls, value):
        if isinstance(value, ObjectId):
            return str(value)
        if isinstance(value, str) and ObjectId.is_valid(value):
            return value
        raise ValueError("Invalid ObjectId format")

    @classmethod
    def __get_pydantic_json_schema__(
        cls, core_schema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        return {"type": "string"}


def validate_cart_total(func: Callable) -> Callable:
    """Decorator to validate cart totals before executing the main logic."""
    @wraps(func)
    def wrapper(self: BaseModel, *args: Any, **kwargs: Any) -> Any:
        if self.total_price < 0:
            raise ValueError("Total price cannot be negative.")
        if self.total_quantity < 0:
            raise ValueError("Total quantity cannot be negative.")
        # You can add more custom validation logic here if needed
        return func(self, *args, **kwargs)

    return wrapper

