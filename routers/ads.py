from fastapi import APIRouter, Query
from services.ad_service import AdService
from models.ad_models import CampaignUpdate, AdSetCreate, AdCreate

router = APIRouter(tags=["Ads"])


@router.get("/campaigns/{campaign_id}", summary="Get campaign details")
async def get_campaign(campaign_id: str):
    svc = AdService()
    return await svc.get_campaign(campaign_id)


@router.put("/campaigns/{campaign_id}", summary="Update a campaign")
async def update_campaign(campaign_id: str, payload: CampaignUpdate):
    svc = AdService()
    return await svc.update_campaign(campaign_id, payload)


@router.delete("/campaigns/{campaign_id}", summary="Delete a campaign")
async def delete_campaign(campaign_id: str):
    svc = AdService()
    return await svc.delete_campaign(campaign_id)


@router.get("/campaigns/{campaign_id}/adsets", summary="List ad sets in a campaign")
async def list_adsets(campaign_id: str):
    svc = AdService()
    return await svc.list_adsets(campaign_id)


@router.post("/campaigns/{campaign_id}/adsets", summary="Create an ad set")
async def create_adset(campaign_id: str, payload: AdSetCreate):
    svc = AdService()
    return await svc.create_adset(campaign_id, payload)


@router.get("/adsets/{adset_id}", summary="Get ad set details")
async def get_adset(adset_id: str):
    svc = AdService()
    return await svc.get_adset(adset_id)


@router.get("/adsets/{adset_id}/ads", summary="List ads in an ad set")
async def list_ads(adset_id: str):
    svc = AdService()
    return await svc.list_ads(adset_id)


@router.post("/adsets/{adset_id}/ads", summary="Create an ad")
async def create_ad(adset_id: str, account_id: str = Query(..., description="Ad account ID (e.g. act_123)"), payload: AdCreate = ...):
    svc = AdService()
    return await svc.create_ad(adset_id, account_id, payload)


@router.get("/ads/{ad_id}", summary="Get ad details")
async def get_ad(ad_id: str):
    svc = AdService()
    return await svc.get_ad(ad_id)
