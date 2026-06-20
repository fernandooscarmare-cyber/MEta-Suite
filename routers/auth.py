from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from config import settings
from services.meta_client import MetaClient
import httpx

router = APIRouter(prefix="/auth", tags=["Authentication"])

OAUTH_URL = "https://www.facebook.com/dialog/oauth"
TOKEN_URL = "https://graph.facebook.com/oauth/access_token"
LONG_LIVED_URL = "https://graph.facebook.com/oauth/access_token"

SCOPES = ",".join([
    "ads_management",
    "ads_read",
    "business_management",
    "pages_manage_posts",
    "pages_read_engagement",
    "pages_show_list",
    "instagram_basic",
    "instagram_content_publish",
    "instagram_manage_insights",
    "read_insights",
    "pages_manage_ads",
])


class TokenSet(BaseModel):
    access_token: str


@router.get("/login", summary="Redirect to Meta OAuth consent screen")
async def login():
    params = (
        f"client_id={settings.meta_app_id}"
        f"&redirect_uri={settings.meta_redirect_uri}"
        f"&scope={SCOPES}"
        f"&response_type=code"
    )
    return RedirectResponse(url=f"{OAUTH_URL}?{params}")


@router.get("/callback", summary="OAuth callback — exchange code for access token")
async def callback(code: str = Query(...)):
    async with httpx.AsyncClient() as client:
        resp = await client.get(TOKEN_URL, params={
            "client_id": settings.meta_app_id,
            "client_secret": settings.meta_app_secret,
            "redirect_uri": settings.meta_redirect_uri,
            "code": code,
        })
    data = resp.json()
    if "error" in data:
        raise HTTPException(status_code=400, detail=data["error"])

    short_token = data.get("access_token")

    # Exchange for long-lived token
    async with httpx.AsyncClient() as client:
        ll_resp = await client.get(LONG_LIVED_URL, params={
            "grant_type": "fb_exchange_token",
            "client_id": settings.meta_app_id,
            "client_secret": settings.meta_app_secret,
            "fb_exchange_token": short_token,
        })
    ll_data = ll_resp.json()
    if "error" in ll_data:
        raise HTTPException(status_code=400, detail=ll_data["error"])

    return {
        "access_token": ll_data.get("access_token"),
        "token_type": ll_data.get("token_type"),
        "expires_in": ll_data.get("expires_in"),
        "note": "Store this token in META_ACCESS_TOKEN env var",
    }


@router.get("/me", summary="Get authenticated user info")
async def get_me():
    client = MetaClient()
    return await client.get("me", params={"fields": "id,name,email"})


@router.post("/token", summary="Manually set access token for this session")
async def set_token(body: TokenSet):
    settings.meta_access_token = body.access_token
    client = MetaClient(body.access_token)
    me = await client.get("me", params={"fields": "id,name"})
    return {"message": "Token accepted", "user": me}
