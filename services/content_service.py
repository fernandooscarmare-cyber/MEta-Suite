"""
Content publishing service — Facebook Pages and Instagram organic content.
"""

from services.meta_client import MetaClient
from models.content_models import (
    FacebookPostCreate,
    PhotoUploadCreate,
    VideoUploadCreate,
    InstagramPostCreate,
    InstagramReelCreate,
)

PAGE_FIELDS = "id,name,access_token,category,fan_count,picture,link"
MEDIA_FIELDS = "id,media_type,media_url,thumbnail_url,caption,timestamp,permalink,like_count,comments_count"


class ContentService:
    def __init__(self, access_token: str | None = None):
        self.client = MetaClient(access_token)

    # ---- Facebook Pages ----

    async def list_pages(self) -> dict:
        return await self.client.get(
            "me/accounts",
            params={"fields": PAGE_FIELDS, "limit": 100},
        )

    async def get_page(self, page_id: str) -> dict:
        return await self.client.get(
            page_id,
            params={"fields": PAGE_FIELDS},
        )

    # ---- Facebook Posts ----

    async def publish_post(self, page_id: str, page_token: str, payload: FacebookPostCreate) -> dict:
        """Publish a text/link post to a Facebook Page feed."""
        client = MetaClient(page_token)
        data: dict = {}
        if payload.message:
            data["message"] = payload.message
        if payload.link:
            data["link"] = payload.link
        if not payload.published:
            data["published"] = "false"
        if payload.scheduled_publish_time:
            data["scheduled_publish_time"] = str(payload.scheduled_publish_time)
            data["published"] = "false"
        return await client.post(f"{page_id}/feed", data=data)

    async def publish_photo(self, page_id: str, page_token: str, payload: PhotoUploadCreate) -> dict:
        """Upload and publish a photo to a Facebook Page."""
        client = MetaClient(page_token)
        data: dict = {}
        if payload.url:
            data["url"] = payload.url
        if payload.caption:
            data["caption"] = payload.caption
        if not payload.published:
            data["published"] = "false"
        return await client.post(f"{page_id}/photos", data=data)

    async def publish_video(self, page_id: str, page_token: str, payload: VideoUploadCreate) -> dict:
        """Upload a video to a Facebook Page via file URL."""
        client = MetaClient(page_token)
        data: dict = {}
        if payload.file_url:
            data["file_url"] = payload.file_url
        if payload.title:
            data["title"] = payload.title
        if payload.description:
            data["description"] = payload.description
        if not payload.published:
            data["published"] = "false"
        if payload.scheduled_publish_time:
            data["scheduled_publish_time"] = str(payload.scheduled_publish_time)
            data["published"] = "false"
        return await client.post(f"{page_id}/videos", data=data)

    async def list_page_posts(self, page_id: str, page_token: str) -> dict:
        client = MetaClient(page_token)
        return await client.get(
            f"{page_id}/feed",
            params={"fields": "id,message,story,created_time,permalink_url", "limit": 25},
        )

    # ---- Instagram ----

    async def list_instagram_media(self, ig_account_id: str) -> dict:
        return await self.client.get(
            f"{ig_account_id}/media",
            params={"fields": MEDIA_FIELDS, "limit": 25},
        )

    async def publish_instagram_post(self, ig_account_id: str, payload: InstagramPostCreate) -> dict:
        """
        Two-step Instagram content publishing:
        1. Create a media container.
        2. Publish the container.
        """
        container_data: dict = {
            "caption": payload.caption or "",
            "media_type": payload.media_type,
        }
        if payload.media_type == "IMAGE":
            container_data["image_url"] = payload.image_url
        elif payload.media_type == "VIDEO":
            container_data["video_url"] = payload.video_url
            container_data["media_type"] = "VIDEO"
        if payload.location_id:
            container_data["location_id"] = payload.location_id

        container_resp = await self.client.post(
            f"{ig_account_id}/media", data=container_data
        )
        container_id = container_resp.get("id")

        # Publish the container
        publish_resp = await self.client.post(
            f"{ig_account_id}/media_publish",
            data={"creation_id": container_id},
        )
        return {**publish_resp, "container_id": container_id}

    async def publish_instagram_reel(self, ig_account_id: str, payload: InstagramReelCreate) -> dict:
        """
        Two-step Instagram Reel publishing:
        1. Create a REELS container.
        2. Publish the container.
        """
        container_data: dict = {
            "media_type": "REELS",
            "video_url": payload.video_url,
            "share_to_feed": str(payload.share_to_feed).lower(),
        }
        if payload.caption:
            container_data["caption"] = payload.caption
        if payload.location_id:
            container_data["location_id"] = payload.location_id
        if payload.thumb_offset is not None:
            container_data["thumb_offset"] = str(payload.thumb_offset)

        container_resp = await self.client.post(
            f"{ig_account_id}/media", data=container_data
        )
        container_id = container_resp.get("id")

        publish_resp = await self.client.post(
            f"{ig_account_id}/media_publish",
            data={"creation_id": container_id},
        )
        return {**publish_resp, "container_id": container_id}
