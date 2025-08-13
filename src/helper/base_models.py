from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from src.helper import model_fuctions

class CreationBaseModel(BaseModel):
    id: model_fuctions.PyObjectId = Field(
        default_factory=model_fuctions.PyObjectId, alias="_id"
    )
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {model_fuctions.PyObjectId: str}
        # allow_population_by_field_name = True
