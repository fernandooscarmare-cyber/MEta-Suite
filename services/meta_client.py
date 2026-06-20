"""
Base async Meta Graph API client.
All requests auto-inject the configured access token.
A per-request token can be provided to override the default (e.g. page tokens).
"""

import httpx
from fastapi import HTTPException
from config import settings


class MetaClient:
    def __init__(self, access_token: str | None = None):
        self._access_token = access_token or settings.meta_access_token
        self._base_url = f"https://graph.facebook.com/{settings.meta_api_version}"

    def _inject_token(self, params: dict | None) -> dict:
        p = params.copy() if params else {}
        p.setdefault("access_token", self._access_token)
        return p

    def _raise_for_meta_error(self, data: dict) -> None:
        """Raise HTTPException when Meta returns an error object."""
        error = data.get("error")
        if error:
            msg = error.get("message", "Unknown Meta API error")
            code = error.get("code", 400)
            fbtrace = error.get("fbtrace_id", "")
            raise HTTPException(
                status_code=400,
                detail={
                    "meta_error": msg,
                    "error_code": code,
                    "fbtrace_id": fbtrace,
                },
            )

    async def get(self, endpoint: str, params: dict | None = None) -> dict:
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, params=self._inject_token(params))
        try:
            data = resp.json()
        except Exception:
            raise HTTPException(status_code=502, detail="Non-JSON response from Meta API")
        self._raise_for_meta_error(data)
        return data

    async def post(self, endpoint: str, data: dict | None = None, params: dict | None = None) -> dict:
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        payload = data.copy() if data else {}
        payload.setdefault("access_token", self._access_token)
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(url, data=payload, params=params or {})
        try:
            result = resp.json()
        except Exception:
            raise HTTPException(status_code=502, detail="Non-JSON response from Meta API")
        self._raise_for_meta_error(result)
        return result

    async def delete(self, endpoint: str, params: dict | None = None) -> dict:
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.delete(url, params=self._inject_token(params))
        try:
            data = resp.json()
        except Exception:
            raise HTTPException(status_code=502, detail="Non-JSON response from Meta API")
        self._raise_for_meta_error(data)
        return data

    async def get_paginated(self, endpoint: str, params: dict | None = None) -> list:
        """Fetch all pages of a paginated Meta API response."""
        results = []
        p = self._inject_token(params)
        url = f"{self._base_url}/{endpoint.lstrip('/')}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            while url:
                resp = await client.get(url, params=p)
                try:
                    data = resp.json()
                except Exception:
                    raise HTTPException(status_code=502, detail="Non-JSON response from Meta API")
                self._raise_for_meta_error(data)
                results.extend(data.get("data", []))
                url = data.get("paging", {}).get("next")
                p = {}  # next URL already includes all params

        return results
