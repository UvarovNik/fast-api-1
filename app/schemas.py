from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, model_validator

PriceField = Annotated[
    Decimal,
    Field(ge=0, max_digits=12, decimal_places=2, description="Цена объявления"),
    PlainSerializer(lambda v: float(v), return_type=float, when_used="json"),
]


class AdvertisementCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Заголовок")
    description: str = Field(..., min_length=1, description="Описание")
    price: PriceField
    author: str = Field(..., min_length=1, max_length=120, description="Автор")


class AdvertisementUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, min_length=1)
    price: PriceField | None = Field(default=None)
    author: str | None = Field(default=None, min_length=1, max_length=120)

    @model_validator(mode="after")
    def reject_explicit_nulls(self) -> "AdvertisementUpdate":
        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"Поле '{field_name}' не может быть null")
        return self


class AdvertisementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    price: PriceField
    author: str
    created_at: datetime


class DeleteResponse(BaseModel):
    status: str = "deleted"
    id: int
