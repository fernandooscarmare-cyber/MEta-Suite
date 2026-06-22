"""
Community Manager router — one-click multi-platform video publishing with AI captions.
"""

import os
import uuid
import aiofiles

from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

from services.claude_service import ClaudeService
from services.content_service import ContentService
from services.tiktok_service import TikTokService
from services.youtube_service import YouTubeService
from models.content_models import InstagramReelCreate
from config import settings

router = APIRouter(prefix="/community-manager", tags=["Community Manager"])

UPLOAD_DIR = "/tmp/cm_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── UI ────────────────────────────────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse)
async def community_manager_ui():
    with open(os.path.join(os.path.dirname(__file__), "../static/community_manager.html")) as f:
        return f.read()


# ── AI Description ────────────────────────────────────────────────────────────

@router.post("/generate-description")
async def generate_description(
    video: UploadFile = File(...),
    platforms: str = Form("Instagram,TikTok,YouTube Shorts"),
):
    """Upload a video file and get an AI-generated caption/description."""
    video_bytes = await video.read()
    platform_list = [p.strip() for p in platforms.split(",") if p.strip()]

    try:
        svc = ClaudeService()
        description = await svc.generate_description(
            video_bytes=video_bytes,
            filename=video.filename or "video.mp4",
            platforms=platform_list,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error generando descripción: {exc}")

    # Save the file temporarily so /publish can reference it
    file_id = str(uuid.uuid4())
    ext = (video.filename or "video.mp4").rsplit(".", 1)[-1]
    tmp_path = os.path.join(UPLOAD_DIR, f"{file_id}.{ext}")
    async with aiofiles.open(tmp_path, "wb") as f:
        await f.write(video_bytes)

    return {"description": description, "file_id": file_id, "filename": video.filename}


# ── Publish ───────────────────────────────────────────────────────────────────

@router.post("/publish")
async def publish(
    file_id: str = Form(...),
    description: str = Form(...),
    platforms: str = Form(...),
    ig_account_id: str = Form(""),
    ig_access_token: str = Form(""),
):
    """
    Publish a previously uploaded video to the selected platforms.
    platforms: comma-separated list from: Instagram, TikTok, YouTube Shorts
    """
    # Locate temp file
    matches = [f for f in os.listdir(UPLOAD_DIR) if f.startswith(file_id)]
    if not matches:
        raise HTTPException(status_code=404, detail="Archivo no encontrado. Vuelve a subirlo.")

    tmp_path = os.path.join(UPLOAD_DIR, matches[0])
    selected = [p.strip() for p in platforms.split(",") if p.strip()]
    results: dict[str, dict] = {}

    # Build a public URL for APIs that require URL-based uploads.
    # In production, upload to S3/GCS and use that URL here.
    # For local dev we expose the temp file via a route added below.
    video_public_url = f"{settings.meta_redirect_uri.rsplit('/auth', 1)[0]}/community-manager/video/{file_id}"

    for platform in selected:
        try:
            if platform == "Instagram":
                if not ig_account_id or not ig_access_token:
                    results["Instagram"] = {"error": "Faltan ig_account_id o ig_access_token"}
                    continue
                svc = ContentService(ig_access_token)
                reel_payload = InstagramReelCreate(
                    video_url=video_public_url,
                    caption=description,
                    share_to_feed=True,
                )
                resp = await svc.publish_instagram_reel(ig_account_id, reel_payload)
                results["Instagram"] = {"ok": True, **resp}

            elif platform == "TikTok":
                svc_tt = TikTokService()
                resp = await svc_tt.publish_video(video_url=video_public_url, caption=description)
                results["TikTok"] = {"ok": True, **resp}

            elif platform == "YouTube Shorts":
                svc_yt = YouTubeService()
                title = description.split("\n")[0][:100] or "Mi video"
                resp = await svc_yt.upload_short(
                    video_url=video_public_url,
                    title=title,
                    description=description,
                )
                results["YouTube Shorts"] = {"ok": True, **resp}

        except Exception as exc:
            results[platform] = {"error": str(exc)}

    all_ok = all("ok" in v for v in results.values())
    return JSONResponse(
        status_code=200 if all_ok else 207,
        content={"results": results},
    )


@router.get("/video/{file_id}")
async def serve_video(file_id: str):
    """Serve a temporarily stored video file (for local/dev use)."""
    matches = [f for f in os.listdir(UPLOAD_DIR) if f.startswith(file_id)]
    if not matches:
        raise HTTPException(status_code=404)
    from fastapi.responses import FileResponse
    return FileResponse(os.path.join(UPLOAD_DIR, matches[0]))
