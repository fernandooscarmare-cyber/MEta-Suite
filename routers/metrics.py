from fastapi import APIRouter, Header, HTTPException, Query
from typing import Optional
from services.metrics_service import MetricsService

router = APIRouter(prefix="/metrics", tags=["Metrics & Insights"])


def _require_page_token(x_page_token: Optional[str]) -> str:
    if not x_page_token:
        raise HTTPException(
            status_code=400,
            detail="X-Page-Token header is required for page metrics",
        )
    return x_page_token


@router.get("/page/{page_id}", summary="Get Facebook Page insights")
async def get_page_insights(
    page_id: str,
    x_page_token: Optional[str] = Header(None),
    period: str = Query("day", description="day, week, or month"),
    since: Optional[str] = Query(None, description="Start date YYYY-MM-DD"),
    until: Optional[str] = Query(None, description="End date YYYY-MM-DD"),
):
    page_token = _require_page_token(x_page_token)
    svc = MetricsService()
    return await svc.get_page_insights(page_id, page_token, period, since, until)


@router.get("/post/{post_id}", summary="Get a Facebook post's insights")
async def get_post_insights(
    post_id: str,
    period: str = Query("lifetime"),
    since: Optional[str] = Query(None),
    until: Optional[str] = Query(None),
):
    svc = MetricsService()
    return await svc.get_post_insights(post_id, period, since, until)


@router.get("/ad-account/{account_id}", summary="Get ad account spend and performance insights")
async def get_ad_account_insights(
    account_id: str,
    period: str = Query("day"),
    since: Optional[str] = Query(None, description="YYYY-MM-DD"),
    until: Optional[str] = Query(None, description="YYYY-MM-DD"),
):
    svc = MetricsService()
    return await svc.get_ad_account_insights(account_id, period, since, until)


@router.get("/campaign/{campaign_id}", summary="Get campaign performance insights")
async def get_campaign_insights(
    campaign_id: str,
    period: str = Query("day"),
    since: Optional[str] = Query(None),
    until: Optional[str] = Query(None),
):
    svc = MetricsService()
    return await svc.get_campaign_insights(campaign_id, period, since, until)


@router.get("/instagram/{ig_account_id}", summary="Get Instagram account insights")
async def get_instagram_insights(
    ig_account_id: str,
    period: str = Query("day", description="day, week, or month"),
    since: Optional[str] = Query(None),
    until: Optional[str] = Query(None),
):
    svc = MetricsService()
    return await svc.get_instagram_insights(ig_account_id, period, since, until)
