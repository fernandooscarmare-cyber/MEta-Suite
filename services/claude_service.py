"""
Claude AI service — generates video descriptions using vision capabilities.
"""

import base64
import httpx
from config import settings


class ClaudeService:
    API_URL = "https://api.anthropic.com/v1/messages"
    MODEL = "claude-sonnet-4-6"

    def __init__(self):
        self.api_key = settings.anthropic_api_key

    async def generate_description(
        self,
        video_url: str | None = None,
        video_bytes: bytes | None = None,
        filename: str = "video.mp4",
        platforms: list[str] | None = None,
    ) -> str:
        """
        Generate a caption/description for a video.
        Accepts either a public URL or raw bytes (base64-encoded for the API).
        """
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY no configurada.")

        platforms = platforms or ["Instagram", "TikTok", "YouTube Shorts"]
        platform_str = ", ".join(platforms)

        prompt = (
            f"Eres un experto community manager. Analiza este video y genera una descripción "
            f"atractiva y optimizada para publicar en: {platform_str}.\n\n"
            "La descripción debe:\n"
            "- Ser llamativa y auténtica\n"
            "- Incluir hashtags relevantes al final\n"
            "- Tener un call-to-action\n"
            "- Estar en el idioma del contenido del video (español si hay texto en español)\n"
            "- Ser concisa (máx. 2200 caracteres para Instagram)\n\n"
            "Devuelve ÚNICAMENTE la descripción lista para copiar, sin explicaciones adicionales."
        )

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

        # Build content blocks
        if video_url:
            # Use URL reference — Claude can fetch public URLs
            content = [
                {
                    "type": "text",
                    "text": f"Aquí está el video a analizar (URL: {video_url}):\n\n{prompt}",
                }
            ]
        elif video_bytes:
            # Encode first frame hint — send as document with base64
            b64 = base64.standard_b64encode(video_bytes[:5_000_000]).decode()
            media_type = "video/mp4"
            if filename.endswith(".mov"):
                media_type = "video/quicktime"
            elif filename.endswith(".webm"):
                media_type = "video/webm"
            content = [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": b64,
                    },
                },
                {"type": "text", "text": prompt},
            ]
        else:
            raise ValueError("Se requiere video_url o video_bytes.")

        payload = {
            "model": self.MODEL,
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": content}],
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(self.API_URL, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data["content"][0]["text"].strip()
