"""Pydantic models for API request/response validation."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class StockDataPoint(BaseModel):
    """Single data point for stock price."""
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    daily_return: Optional[float] = None
    moving_avg_7d: Optional[float] = None
    volatility_score: Optional[float] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class StockDataResponse(BaseModel):
    """Response model for stock data endpoint."""
    symbol: str
    data: List[StockDataPoint]
    count: int

class StockSummary(BaseModel):
    """Response model for stock summary endpoint."""
    symbol: str
    week52_high: float
    week52_low: float
    avg_close: float
    current_price: float
    volatility_score: Optional[float] = None

class Company(BaseModel):
    """Model for company information."""
    symbol: str
    name: str

class CompaniesResponse(BaseModel):
    """Response model for companies endpoint."""
    companies: List[Company]
    count: int

class StockComparison(BaseModel):
    """Model for comparing two stocks."""
    symbol1: str
    symbol2: str
    correlation: float
    symbol1_avg_return: float
    symbol2_avg_return: float
    symbol1_volatility: float
    symbol2_volatility: float

class StockComparisonResponse(BaseModel):
    """Response model for stock comparison."""
    comparison: StockComparison
    message: str

