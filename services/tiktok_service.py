"""
TikTok Content Posting API v2 service.
Docs: https://developers.tiktok.com/doc/content-posting-api-get-started
"""

import httpx
from config import settings


class TikTokService:
    BASE_URL = "https://open.tiktokapis.com/v2"

    def __init__(self):
        self.access_token = settings.tiktok_access_token

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json; charset=UTF-8",
        }

    async def get_creator_info(self) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{self.BASE_URL}/post/publish/creator_info/query/",
                headers=self._headers(),
                json={},
            )
            resp.raise_for_status()
            return resp.json()

    async def publish_video(
        self,
        video_url: str,
        caption: str,
        privacy: str = "PUBLIC_TO_EVERYONE",
    ) -> dict:
        """
        Direct post a video to TikTok via URL.
        privacy: PUBLIC_TO_EVERYONE | MUTUAL_FOLLOW_FRIENDS | FOLLOWER_OF_CREATOR | SELF_ONLY
        """
        if not self.access_token:
            raise ValueError("TIKTOK_ACCESS_TOKEN no configurada.")

        payload = {
            "post_info": {
                "title": caption[:2200],
                "privacy_level": privacy,
                "disable_duet": False,
                "disable_comment": False,
                "disable_stitch": False,
                "video_cover_timestamp_ms": 1000,
            },
            "source_info": {
                "source": "PULL_FROM_URL",
                "video_url": video_url,
            },
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{self.BASE_URL}/post/publish/video/init/",
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()
