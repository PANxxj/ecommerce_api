from pydantic import BaseModel,Field
from src.helper import model_fuctions,base_models
from typing import Optional, List, Dict, Any

class CartItem(base_models.CreationBaseModel):
    product_variant_id: model_fuctions.PyObjectId  = Field(..., alias="product_variant_id")
    quantity: int = Field(..., ge=1)
    variant_id: Optional[str] = Field(None, min_length=24, max_length=24)   
    attributes: Optional[Dict[str, Any]] = None
    
    
class Cart(base_models.CreationBaseModel):
    user_id: model_fuctions.PyObjectId =Field(...,alias="user_id")
    items: List[CartItem] = Field(default_factory=list)
    total_price: float = Field(0.0, ge=0.0)
    total_quantity: int = Field(0, ge=0)

    @model_fuctions.validate_cart_total
    def validate_cart(self):
        if not self.items:
            raise ValueError("Cart must contain at least one item.")
        if self.total_price < 0:
            raise ValueError("Total price cannot be negative.")
        if self.total_quantity < 0:
            raise ValueError("Total quantity cannot be negative.")
        return self
    
    