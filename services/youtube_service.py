"""
YouTube Data API v3 service — upload videos as YouTube Shorts.
Uses OAuth2 refresh token flow (no browser needed after initial setup).
"""

import httpx
from config import settings


TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"


class YouTubeService:
    def __init__(self):
        self.client_id = settings.youtube_client_id
        self.client_secret = settings.youtube_client_secret
        self.refresh_token = settings.youtube_refresh_token
        self._access_token: str | None = None

    async def _get_access_token(self) -> str:
        if not self.refresh_token:
            raise ValueError("YOUTUBE_REFRESH_TOKEN no configurada.")
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                TOKEN_URL,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "refresh_token": self.refresh_token,
                    "grant_type": "refresh_token",
                },
            )
            resp.raise_for_status()
            return resp.json()["access_token"]

    async def upload_short(
        self,
        video_url: str,
        title: str,
        description: str,
        privacy: str = "public",
    ) -> dict:
        """
        Download the video from video_url and upload it as a YouTube Short.
        privacy: public | unlisted | private
        """
        access_token = await self._get_access_token()
        headers_auth = {"Authorization": f"Bearer {access_token}"}

        # Download video content
        async with httpx.AsyncClient(timeout=120, follow_redirects=True) as client:
            dl = await client.get(video_url)
            dl.raise_for_status()
            video_content = dl.content
            content_type = dl.headers.get("content-type", "video/mp4")

        # Shorts title must include #Shorts or be vertical ≤60s — we append tag
        shorts_title = title[:97] + " #Shorts" if "#Shorts" not in title else title

        metadata = {
            "snippet": {
                "title": shorts_title,
                "description": description,
                "tags": ["Shorts"],
                "categoryId": "22",  # People & Blogs
            },
            "status": {"privacyStatus": privacy},
        }

        # Resumable upload
        async with httpx.AsyncClient(timeout=300) as client:
            init_resp = await client.post(
                f"{UPLOAD_URL}?uploadType=resumable&part=snippet,status",
                headers={
                    **headers_auth,
                    "Content-Type": "application/json; charset=UTF-8",
                    "X-Upload-Content-Type": content_type,
                    "X-Upload-Content-Length": str(len(video_content)),
                },
                json=metadata,
            )
            init_resp.raise_for_status()
            upload_uri = init_resp.headers["Location"]

            upload_resp = await client.put(
                upload_uri,
                content=video_content,
                headers={
                    **headers_auth,
                    "Content-Type": content_type,
                    "Content-Length": str(len(video_content)),
                },
            )
            upload_resp.raise_for_status()
            return upload_resp.json()
