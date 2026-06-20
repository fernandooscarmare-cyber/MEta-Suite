from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict


class InsightValue(BaseModel):
    value: Any
    end_time: Optional[str] = None


class InsightMetric(BaseModel):
    name: str
    period: Optional[str] = None
    values: Optional[List[InsightValue]] = None
    title: Optional[str] = None
    description: Optional[str] = None
    id: Optional[str] = None


class PageInsights(BaseModel):
    page_id: str
    metrics: List[InsightMetric]
    period: Optional[str] = None
    since: Optional[str] = None
    until: Optional[str] = None


class PostInsights(BaseModel):
    post_id: str
    metrics: List[InsightMetric]


class AdAccountInsights(BaseModel):
    account_id: str
    data: List[Dict[str, Any]]
    paging: Optional[Any] = None
    summary: Optional[Dict[str, Any]] = None


class CampaignInsights(BaseModel):
    campaign_id: str
    data: List[Dict[str, Any]]
    paging: Optional[Any] = None
    summary: Optional[Dict[str, Any]] = None


class InstagramInsights(BaseModel):
    ig_account_id: str
    metrics: List[InsightMetric]
    period: Optional[str] = None
    since: Optional[str] = None
    until: Optional[str] = None


class InsightsParams(BaseModel):
    since: Optional[str] = Field(None, description="Start date YYYY-MM-DD")
    until: Optional[str] = Field(None, description="End date YYYY-MM-DD")
    period: str = Field("day", description="day, week, or month")
