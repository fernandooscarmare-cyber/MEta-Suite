from fastapi import APIRouter, Query
from services.ad_service import AdService
from models.ad_models import CampaignCreate

router = APIRouter(prefix="/ad-accounts", tags=["Ad Accounts"])


@router.get("", summary="List all ad accounts for the authenticated user")
async def list_ad_accounts():
    svc = AdService()
    return await svc.list_ad_accounts()


@router.get("/{account_id}", summary="Get a specific ad account")
async def get_ad_account(account_id: str):
    svc = AdService()
    return await svc.get_ad_account(account_id)


@router.get("/{account_id}/campaigns", summary="List campaigns for an ad account")
async def list_campaigns(account_id: str):
    svc = AdService()
    return await svc.list_campaigns(account_id)


@router.post("/{account_id}/campaigns", summary="Create a new campaign")
async def create_campaign(account_id: str, payload: CampaignCreate):
    svc = AdService()
    return await svc.create_campaign(account_id, payload)
