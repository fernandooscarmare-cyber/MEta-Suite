"""
Ad management service — wraps Meta Marketing API calls for campaigns, ad sets, and ads.
"""

import json
from fastapi import HTTPException
from services.meta_client import MetaClient
from models.ad_models import (
    CampaignCreate,
    CampaignUpdate,
    AdSetCreate,
    AdCreate,
)

AD_ACCOUNT_FIELDS = "id,name,account_id,account_status,currency,timezone_name,amount_spent,balance"
CAMPAIGN_FIELDS = "id,name,objective,status,effective_status,daily_budget,lifetime_budget,start_time,stop_time,created_time,updated_time"
ADSET_FIELDS = "id,name,campaign_id,status,effective_status,daily_budget,lifetime_budget,billing_event,optimization_goal,start_time,end_time,created_time"
AD_FIELDS = "id,name,adset_id,campaign_id,status,effective_status,creative,created_time,updated_time"


class AdService:
    def __init__(self, access_token: str | None = None):
        self.client = MetaClient(access_token)

    # ---- Ad Accounts ----

    async def list_ad_accounts(self) -> dict:
        return await self.client.get(
            "me/adaccounts",
            params={"fields": AD_ACCOUNT_FIELDS, "limit": 100},
        )

    async def get_ad_account(self, account_id: str) -> dict:
        return await self.client.get(
            f"act_{account_id.lstrip('act_')}",
            params={"fields": AD_ACCOUNT_FIELDS},
        )

    # ---- Campaigns ----

    async def list_campaigns(self, account_id: str) -> dict:
        act = f"act_{account_id.lstrip('act_')}"
        return await self.client.get(
            f"{act}/campaigns",
            params={"fields": CAMPAIGN_FIELDS, "limit": 100},
        )

    async def create_campaign(self, account_id: str, payload: CampaignCreate) -> dict:
        act = f"act_{account_id.lstrip('act_')}"
        data: dict = {
            "name": payload.name,
            "objective": payload.objective.value,
            "status": payload.status.value,
            "special_ad_categories": json.dumps(payload.special_ad_categories or []),
        }
        if payload.daily_budget is not None:
            data["daily_budget"] = str(payload.daily_budget)
        if payload.lifetime_budget is not None:
            data["lifetime_budget"] = str(payload.lifetime_budget)
        if payload.start_time:
            data["start_time"] = payload.start_time
        if payload.stop_time:
            data["stop_time"] = payload.stop_time
        return await self.client.post(f"{act}/campaigns", data=data)

    async def get_campaign(self, campaign_id: str) -> dict:
        return await self.client.get(
            campaign_id,
            params={"fields": CAMPAIGN_FIELDS},
        )

    async def update_campaign(self, campaign_id: str, payload: CampaignUpdate) -> dict:
        data: dict = {}
        if payload.name is not None:
            data["name"] = payload.name
        if payload.status is not None:
            data["status"] = payload.status.value
        if payload.daily_budget is not None:
            data["daily_budget"] = str(payload.daily_budget)
        if payload.lifetime_budget is not None:
            data["lifetime_budget"] = str(payload.lifetime_budget)
        if payload.start_time:
            data["start_time"] = payload.start_time
        if payload.stop_time:
            data["stop_time"] = payload.stop_time
        if not data:
            raise HTTPException(status_code=400, detail="No fields provided for update")
        return await self.client.post(campaign_id, data=data)

    async def delete_campaign(self, campaign_id: str) -> dict:
        return await self.client.delete(campaign_id)

    # ---- Ad Sets ----

    async def list_adsets(self, campaign_id: str) -> dict:
        return await self.client.get(
            f"{campaign_id}/adsets",
            params={"fields": ADSET_FIELDS, "limit": 100},
        )

    async def create_adset(self, campaign_id: str, payload: AdSetCreate) -> dict:
        # Determine account id from campaign — we receive it from the router via payload
        act = f"act_{payload.campaign_id.lstrip('act_')}" if payload.campaign_id.startswith("act_") else payload.campaign_id

        targeting = payload.targeting.model_dump(exclude_none=True)
        data: dict = {
            "name": payload.name,
            "campaign_id": campaign_id,
            "billing_event": payload.billing_event.value,
            "optimization_goal": payload.optimization_goal.value,
            "status": payload.status.value,
            "targeting": json.dumps(targeting),
        }
        if payload.daily_budget is not None:
            data["daily_budget"] = str(payload.daily_budget)
        if payload.lifetime_budget is not None:
            data["lifetime_budget"] = str(payload.lifetime_budget)
        if payload.bid_amount is not None:
            data["bid_amount"] = str(payload.bid_amount)
        if payload.start_time:
            data["start_time"] = payload.start_time
        if payload.end_time:
            data["end_time"] = payload.end_time

        # Post to the ad account derived from the campaign's account
        # Meta requires posting adsets to act_{account_id}/adsets
        # We need the account_id; clients should provide it in campaign_id field as act_xxx
        account_id = payload.campaign_id if payload.campaign_id.startswith("act_") else f"act_{payload.campaign_id}"
        return await self.client.post(f"{account_id}/adsets", data=data)

    async def get_adset(self, adset_id: str) -> dict:
        return await self.client.get(adset_id, params={"fields": ADSET_FIELDS})

    # ---- Ads ----

    async def list_ads(self, adset_id: str) -> dict:
        return await self.client.get(
            f"{adset_id}/ads",
            params={"fields": AD_FIELDS, "limit": 100},
        )

    async def create_ad(self, adset_id: str, account_id: str, payload: AdCreate) -> dict:
        act = f"act_{account_id.lstrip('act_')}"
        creative_data = payload.creative.model_dump(exclude_none=True)

        # First create the creative
        creative_resp = await self.client.post(f"{act}/adcreatives", data={
            **{k: json.dumps(v) if isinstance(v, dict) else str(v) for k, v in creative_data.items()},
        })
        creative_id = creative_resp.get("id")

        data: dict = {
            "name": payload.name,
            "adset_id": adset_id,
            "creative": json.dumps({"creative_id": creative_id}),
            "status": payload.status.value,
        }
        if payload.tracking_specs:
            data["tracking_specs"] = json.dumps(payload.tracking_specs)

        return await self.client.post(f"{act}/ads", data=data)

    async def get_ad(self, ad_id: str) -> dict:
        return await self.client.get(ad_id, params={"fields": AD_FIELDS})
