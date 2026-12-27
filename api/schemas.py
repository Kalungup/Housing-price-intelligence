
from pydantic import BaseModel, Field


class PropertyInput(BaseModel):
    bedrooms: int = Field(ge=0)
    bathrooms: float = Field(ge=0)
    sqft_living: float = Field(gt=0)
    sqft_lot: float = Field(gt=0)
    floors: float = Field(gt=0)
    waterfront: int = Field(ge=0, le=1)
    view: int = Field(ge=0, le=4)
    condition: int = Field(ge=1, le=5)
    grade: int = Field(ge=1, le=13)
    sqft_above: float = Field(ge=0)
    sqft_basement: float = Field(ge=0)
    yr_built: int = Field(ge=1800, le=2026)
    yr_renovated: int = Field(ge=0, le=2026)
    zipcode: str
    lat: float
    long: float
    sqft_living15: float = Field(ge=0)
    sqft_lot15: float = Field(ge=0)
    was_renovated: int = Field(ge=0, le=1)


class PredictionResponse(BaseModel):
    predicted_price_usd: float
    currency: str = "USD"
