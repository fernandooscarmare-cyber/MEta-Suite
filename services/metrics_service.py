"""
Metrics / Insights service — wraps Meta Insights API for pages, posts, ads, and Instagram.
"""

from typing import Optional
from services.meta_client import MetaClient

PAGE_INSIGHT_METRICS = ",".join([
    "page_fans",
    "page_impressions",
    "page_impressions_unique",
    "page_engaged_users",
    "page_post_engagements",
    "page_views_total",
    "page_fan_adds",
    "page_fan_removes",
])

POST_INSIGHT_METRICS = ",".join([
    "post_impressions",
    "post_impressions_unique",
    "post_engaged_users",
    "post_clicks",
    "post_reactions_by_type_total",
    "post_video_views",
    "post_video_complete_views_organic",
])

AD_INSIGHT_FIELDS = ",".join([
    "account_id",
    "account_name",
    "impressions",
    "clicks",
    "spend",
    "reach",
    "cpm",
    "cpc",
    "ctr",
    "actions",
    "action_values",
    "date_start",
    "date_stop",
])

CAMPAIGN_INSIGHT_FIELDS = ",".join([
    "campaign_id",
    "campaign_name",
    "impressions",
    "clicks",
    "spend",
    "reach",
    "cpm",
    "cpc",
    "ctr",
    "actions",
    "action_values",
    "date_start",
    "date_stop",
])

IG_INSIGHT_METRICS = ",".join([
    "impressions",
    "reach",
    "profile_views",
    "website_clicks",
    "email_contacts",
    "get_directions_clicks",
    "phone_call_clicks",
    "text_message_clicks",
    "follower_count",
])


class MetricsService:
    def __init__(self, access_token: str | None = None):
        self.client = MetaClient(access_token)

    def _date_params(
        self,
        period: str,
        since: Optional[str],
        until: Optional[str],
    ) -> dict:
        p: dict = {"period": period}
        if since:
            p["since"] = since
        if until:
            p["until"] = until
        return p

    # ---- Page Insights ----

    async def get_page_insights(
        self,
        page_id: str,
        page_token: str,
        period: str = "day",
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> dict:
        client = MetaClient(page_token)
        params = {
            "metric": PAGE_INSIGHT_METRICS,
            **self._date_params(period, since, until),
        }
        data = await client.get(f"{page_id}/insights", params=params)
        return {
            "page_id": page_id,
            "metrics": data.get("data", []),
            "period": period,
            "since": since,
            "until": until,
            "paging": data.get("paging"),
        }

    # ---- Post Insights ----

    async def get_post_insights(
        self,
        post_id: str,
        period: str = "lifetime",
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> dict:
        params = {"metric": POST_INSIGHT_METRICS}
        if period != "lifetime":
            params.update(self._date_params(period, since, until))
        data = await self.client.get(f"{post_id}/insights", params=params)
        return {
            "post_id": post_id,
            "metrics": data.get("data", []),
        }

    # ---- Ad Account Insights ----

    async def get_ad_account_insights(
        self,
        account_id: str,
        period: str = "day",
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> dict:
        act = f"act_{account_id.lstrip('act_')}"
        params: dict = {
            "fields": AD_INSIGHT_FIELDS,
            "level": "account",
        }
        if since or until:
            time_range: dict = {}
            if since:
                time_range["since"] = since
            if until:
                time_range["until"] = until
            import json
            params["time_range"] = json.dumps(time_range)
        else:
            params["date_preset"] = "last_30d"

        data = await self.client.get(f"{act}/insights", params=params)
        return {
            "account_id": account_id,
            "data": data.get("data", []),
            "paging": data.get("paging"),
            "summary": data.get("summary"),
        }

    # ---- Campaign Insights ----

    async def get_campaign_insights(
        self,
        campaign_id: str,
        period: str = "day",
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> dict:
        params: dict = {
            "fields": CAMPAIGN_INSIGHT_FIELDS,
            "level": "campaign",
        }
        if since or until:
            time_range: dict = {}
            if since:
                time_range["since"] = since
            if until:
                time_range["until"] = until
            import json
            params["time_range"] = json.dumps(time_range)
        else:
            params["date_preset"] = "last_30d"

        data = await self.client.get(f"{campaign_id}/insights", params=params)
        return {
            "campaign_id": campaign_id,
            "data": data.get("data", []),
            "paging": data.get("paging"),
            "summary": data.get("summary"),
        }

    # ---- Instagram Insights ----

    async def get_instagram_insights(
        self,
        ig_account_id: str,
        period: str = "day",
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> dict:
        params = {
            "metric": IG_INSIGHT_METRICS,
            **self._date_params(period, since, until),
        }
        data = await self.client.get(f"{ig_account_id}/insights", params=params)
        return {
            "ig_account_id": ig_account_id,
            "metrics": data.get("data", []),
            "period": period,
            "since": since,
            "until": until,
            "paging": data.get("paging"),
        }
