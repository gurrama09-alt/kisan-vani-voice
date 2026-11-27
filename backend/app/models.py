from typing import Literal, Optional
from pydantic import BaseModel, Field


LanguageCode = Literal["en", "hi", "te"]
AdviceAction = Literal["Sell today", "Wait 2-3 days", "Price stable"]


class QueryRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=300)
    language: LanguageCode = "en"


class IntentResponse(BaseModel):
    crop: Optional[str] = None
    market: Optional[str] = None
    state: Optional[str] = None
    language: LanguageCode = "en"
    mode: Literal["live", "rules"] = "rules"
    found: bool = False
    raw_query: str = ""


class HistoryPoint(BaseModel):
    date: str
    modal_price: float


class PriceRecord(BaseModel):
    crop: str
    market: str
    state: str
    min_price: float
    max_price: float
    modal_price: float
    unit: str = "Rs/Quintal"
    date: str
    history_7d: list[HistoryPoint] = Field(default_factory=list)


class AdviceResult(BaseModel):
    action: AdviceAction
    action_localized: str
    reason: str
    disclaimer: str
    avg_7d: float
    pct_diff: float
    spoken_text: str


class PriceLookupResponse(BaseModel):
    found: bool
    source: Literal["live", "demo"] = "demo"
    message: Optional[str] = None
    record: Optional[PriceRecord] = None
    advice: Optional[AdviceResult] = None


class CompareMarketItem(BaseModel):
    crop: str
    market: str
    state: str
    min_price: float
    max_price: float
    modal_price: float
    date: str
    is_best: bool = False


class CompareResponse(BaseModel):
    crop: str
    source: Literal["live", "demo"] = "demo"
    markets: list[CompareMarketItem] = Field(default_factory=list)


class HistoryItem(BaseModel):
    id: int
    raw_query: str
    crop: str
    market: str
    state: str
    language: str
    modal_price: float
    advice_action: str
    created_at: str
