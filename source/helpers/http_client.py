from typing import Optional, Dict, Any
from curl_cffi.requests import AsyncSession


class CurlCffiAsyncClient:
    def __init__(
            self,
            headers: Optional[dict[str, str]] = None,
            timeout: int = 30,
            impersonate: str = "chrome120"
    ):
        self.headers = headers or {}
        self.timeout = timeout
        self.impersonate = impersonate

        self.session: Optional[AsyncSession] = None

    async def __aenter__(self):
        self.session = AsyncSession(
            headers=self.headers,
            timeout=self.timeout,
            impersonate=self.impersonate
        )

        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self.session:
            await self.session.close()

    async def get(
            self,
            url: str,
            params: Optional[Dict[str, Any]] = None,
            headers: Optional[Dict[str, str]] = None
    ):
        resp = await self.session.get(
            url,
            params=params,
            headers=headers
        )
        resp.raise_for_status()
        return resp

    async def post(
            self,
            url: str,
            data: Optional[Dict[str, Any]] = None,
            json: Optional[Dict[str, Any]] = None,
            headers: Optional[Dict[str, Any]] = None
    ):
        resp = await self.session.post(
            url,
            data=data,
            json=json,
            headers=headers
        )
        resp.raise_for_status()
        return resp