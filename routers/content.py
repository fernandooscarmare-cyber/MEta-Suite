from fastapi import APIRouter, Header, HTTPException
from typing import Optional
from services.content_service import ContentService
from models.content_models import (
    FacebookPostCreate,
    PhotoUploadCreate,
    VideoUploadCreate,
    InstagramPostCreate,
    InstagramReelCreate,
)

router = APIRouter(tags=["Organic Content"])


def _require_page_token(x_page_token: Optional[str]) -> str:
    if not x_page_token:
        raise HTTPException(
            status_code=400,
            detail="X-Page-Token header is required for page-scoped operations",
        )
    return x_page_token


@router.get("/pages", summary="List Facebook Pages managed by the authenticated user")
async def list_pages():
    svc = ContentService()
    return await svc.list_pages()


@router.get("/pages/{page_id}", summary="Get a specific Facebook Page")
async def get_page(page_id: str):
    svc = ContentService()
    return await svc.get_page(page_id)


@router.get("/pages/{page_id}/posts", summary="List recent posts on a Page")
async def list_page_posts(
    page_id: str,
    x_page_token: Optional[str] = Header(None),
):
    page_token = _require_page_token(x_page_token)
    svc = ContentService()
    return await svc.list_page_posts(page_id, page_token)


@router.post("/pages/{page_id}/posts", summary="Publish a text/link post to a Facebook Page")
async def publish_post(
    page_id: str,
    payload: FacebookPostCreate,
    x_page_token: Optional[str] = Header(None),
):
    page_token = _require_page_token(x_page_token)
    svc = ContentService()
    return await svc.publish_post(page_id, page_token, payload)


@router.post("/pages/{page_id}/photos", summary="Upload and publish a photo to a Facebook Page")
async def publish_photo(
    page_id: str,
    payload: PhotoUploadCreate,
    x_page_token: Optional[str] = Header(None),
):
    page_token = _require_page_token(x_page_token)
    svc = ContentService()
    return await svc.publish_photo(page_id, page_token, payload)


@router.post("/pages/{page_id}/videos", summary="Upload a video to a Facebook Page")
async def publish_video(
    page_id: str,
    payload: VideoUploadCreate,
    x_page_token: Optional[str] = Header(None),
):
    page_token = _require_page_token(x_page_token)
    svc = ContentService()
    return await svc.publish_video(page_id, page_token, payload)


@router.get("/instagram/{ig_account_id}/media", summary="List Instagram media")
async def list_instagram_media(ig_account_id: str):
    svc = ContentService()
    return await svc.list_instagram_media(ig_account_id)


@router.post("/instagram/{ig_account_id}/posts", summary="Publish an Instagram feed post (image or video)")
async def publish_instagram_post(ig_account_id: str, payload: InstagramPostCreate):
    svc = ContentService()
    return await svc.publish_instagram_post(ig_account_id, payload)


@router.post("/instagram/{ig_account_id}/reels", summary="Publish an Instagram Reel")
async def publish_instagram_reel(ig_account_id: str, payload: InstagramReelCreate):
    svc = ContentService()
    return await svc.publish_instagram_reel(ig_account_id, payload)
