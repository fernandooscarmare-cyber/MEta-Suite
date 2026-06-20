from pydantic import BaseModel, Field
from typing import Optional, List, Any
from enum import Enum


class CampaignStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    DELETED = "DELETED"
    ARCHIVED = "ARCHIVED"


class CampaignObjective(str, Enum):
    AWARENESS = "AWARENESS"
    TRAFFIC = "TRAFFIC"
    ENGAGEMENT = "ENGAGEMENT"
    LEADS = "LEADS"
    APP_PROMOTION = "APP_PROMOTION"
    SALES = "SALES"
    OUTCOME_AWARENESS = "OUTCOME_AWARENESS"
    OUTCOME_TRAFFIC = "OUTCOME_TRAFFIC"
    OUTCOME_ENGAGEMENT = "OUTCOME_ENGAGEMENT"
    OUTCOME_LEADS = "OUTCOME_LEADS"
    OUTCOME_APP_PROMOTION = "OUTCOME_APP_PROMOTION"
    OUTCOME_SALES = "OUTCOME_SALES"


class BudgetType(str, Enum):
    DAILY = "daily_budget"
    LIFETIME = "lifetime_budget"


class BillingEvent(str, Enum):
    APP_INSTALLS = "APP_INSTALLS"
    CLICKS = "CLICKS"
    IMPRESSIONS = "IMPRESSIONS"
    LINK_CLICKS = "LINK_CLICKS"
    NONE = "NONE"
    OFFER_CLAIMS = "OFFER_CLAIMS"
    PAGE_LIKES = "PAGE_LIKES"
    POST_ENGAGEMENT = "POST_ENGAGEMENT"
    THRUPLAY = "THRUPLAY"


class OptimizationGoal(str, Enum):
    NONE = "NONE"
    APP_INSTALLS = "APP_INSTALLS"
    AD_RECALL_LIFT = "AD_RECALL_LIFT"
    ENGAGED_USERS = "ENGAGED_USERS"
    EVENT_RESPONSES = "EVENT_RESPONSES"
    IMPRESSIONS = "IMPRESSIONS"
    LEAD_GENERATION = "LEAD_GENERATION"
    LINK_CLICKS = "LINK_CLICKS"
    OFFSITE_CONVERSIONS = "OFFSITE_CONVERSIONS"
    PAGE_LIKES = "PAGE_LIKES"
    POST_ENGAGEMENT = "POST_ENGAGEMENT"
    REACH = "REACH"
    SOCIAL_IMPRESSIONS = "SOCIAL_IMPRESSIONS"
    VIDEO_VIEWS = "VIDEO_VIEWS"
    THRUPLAY = "THRUPLAY"
    VALUE = "VALUE"


# --- Ad Account ---

class AdAccount(BaseModel):
    id: str
    name: str
    account_id: Optional[str] = None
    account_status: Optional[int] = None
    currency: Optional[str] = None
    timezone_name: Optional[str] = None
    amount_spent: Optional[str] = None
    balance: Optional[str] = None


class AdAccountList(BaseModel):
    data: List[AdAccount]
    paging: Optional[Any] = None


# --- Campaign ---

class CampaignCreate(BaseModel):
    name: str
    objective: CampaignObjective
    status: CampaignStatus = CampaignStatus.PAUSED
    daily_budget: Optional[int] = Field(None, description="Daily budget in cents")
    lifetime_budget: Optional[int] = Field(None, description="Lifetime budget in cents")
    start_time: Optional[str] = None
    stop_time: Optional[str] = None
    special_ad_categories: Optional[List[str]] = Field(default_factory=list)


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[CampaignStatus] = None
    daily_budget: Optional[int] = None
    lifetime_budget: Optional[int] = None
    start_time: Optional[str] = None
    stop_time: Optional[str] = None


class Campaign(BaseModel):
    id: str
    name: str
    objective: Optional[str] = None
    status: Optional[str] = None
    effective_status: Optional[str] = None
    daily_budget: Optional[str] = None
    lifetime_budget: Optional[str] = None
    start_time: Optional[str] = None
    stop_time: Optional[str] = None
    created_time: Optional[str] = None
    updated_time: Optional[str] = None


class CampaignList(BaseModel):
    data: List[Campaign]
    paging: Optional[Any] = None


# --- Ad Set ---

class TargetingSpec(BaseModel):
    age_min: Optional[int] = 18
    age_max: Optional[int] = 65
    genders: Optional[List[int]] = None
    geo_locations: Optional[dict] = Field(
        default_factory=lambda: {"countries": ["US"]}
    )
    interests: Optional[List[dict]] = None
    behaviors: Optional[List[dict]] = None


class AdSetCreate(BaseModel):
    name: str
    campaign_id: str
    daily_budget: Optional[int] = None
    lifetime_budget: Optional[int] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    billing_event: BillingEvent = BillingEvent.IMPRESSIONS
    optimization_goal: OptimizationGoal = OptimizationGoal.REACH
    bid_amount: Optional[int] = None
    targeting: TargetingSpec = Field(default_factory=TargetingSpec)
    status: CampaignStatus = CampaignStatus.PAUSED


class AdSet(BaseModel):
    id: str
    name: str
    campaign_id: Optional[str] = None
    status: Optional[str] = None
    effective_status: Optional[str] = None
    daily_budget: Optional[str] = None
    lifetime_budget: Optional[str] = None
    billing_event: Optional[str] = None
    optimization_goal: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    created_time: Optional[str] = None


class AdSetList(BaseModel):
    data: List[AdSet]
    paging: Optional[Any] = None


# --- Ad ---

class AdCreativeSpec(BaseModel):
    name: str
    object_story_spec: Optional[dict] = None
    image_hash: Optional[str] = None
    link_url: Optional[str] = None
    title: Optional[str] = None
    body: Optional[str] = None


class AdCreate(BaseModel):
    name: str
    adset_id: str
    creative: AdCreativeSpec
    status: CampaignStatus = CampaignStatus.PAUSED
    tracking_specs: Optional[List[dict]] = None


class Ad(BaseModel):
    id: str
    name: str
    adset_id: Optional[str] = None
    campaign_id: Optional[str] = None
    status: Optional[str] = None
    effective_status: Optional[str] = None
    creative: Optional[dict] = None
    created_time: Optional[str] = None
    updated_time: Optional[str] = None


class AdList(BaseModel):
    data: List[Ad]
    paging: Optional[Any] = None
