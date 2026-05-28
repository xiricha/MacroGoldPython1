from pydantic import BaseModel
from typing import Optional, List


class Quote(BaseModel):
    symbol: str
    display_name: str
    price: float
    price_text: str
    change_percent: float
    change_percent_text: str
    direction: str
    timestamp_text: str


class AssetAnalysis(BaseModel):
    symbol: str
    display_name: str
    price: float
    change_percent: float
    intraday_move: float
    direction: str
    force: str
    recent_volatility: float
    correlation_with_xauusd: float
    trend_short: str
    trend_medium: str
    trend_long: str
    classification: str


class AlertEvent(BaseModel):
    level: str
    title: str
    technical_reason: str
    interpretation: str
    visual_confirmation: str
    timestamp: str
    symbol: Optional[str] = None


class MacroSnapshot(BaseModel):
    macro_score: float
    regime: str
    xau_bias: str
    assets: List[AssetAnalysis]
    alerts: List[AlertEvent]
    updated_at: str