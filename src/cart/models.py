from pydantic import BaseModel, Field
from src.helper import model_fuctions, base_models
from typing import Optional, List, Dict, Any


class CartItem(base_models.CreationBaseModel):
    product_id: model_fuctions.PyObjectId = Field(..., alias="product_id")
    quantity: int = Field(..., ge=1)
    product_variant_id: Optional[str] = Field(..., alias="product_variant_id")
    attributes: Optional[Dict[str, Any]] = None
    price: float = Field(default=0.0, ge=0.0)

    def item_total_price(self) -> float:
        """Calculate total price for this item (price * quantity)."""
        return self.quantity * self.price


class Cart(base_models.CreationBaseModel):
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    items: List[CartItem] = Field(default_factory=list)
    total_price: float = Field(default=0.0, ge=0.0)
    total_quantity: int = Field(default=0.0, ge=0.0)

    # @model_fuctions.validate_cart_total
    def recalculate_totals(self):
        print("Recalculating totals...")  # Debug line
        self.total_price = sum(item.item_total_price() for item in self.items)
        self.total_quantity = sum(item.quantity for item in self.items)
        print(f"Total Price: {self.total_price}, Total Quantity: {self.total_quantity}")

      # Apply the decorator
    # def validate_cart(self):
    #     if not self.items:
    #         raise ValueError("Cart must contain at least one item.")
    #     return self
