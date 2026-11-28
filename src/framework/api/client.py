"""Async HTTP client used by every service object.

On top of :class:`httpx.AsyncClient` it adds:

* pluggable auth (see :mod:`framework.api.auth`)
* an ``X-Request-Id`` header on every call, for tracing in logs
* retries on network errors and on the status codes in ``settings.retry``
* the request and response attached to the Allure report
* optional ``expected_status`` check with a readable error message
"""

from __future__ import annotations

import logging
import uuid
from types import TracebackType
from typing import Any, Self

import allure
import httpx
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    retry_if_result,
    stop_after_attempt,
    wait_exponential,
)

from ..config import Settings, get_settings
from .auth import AuthStrategy

log = logging.getLogger(__name__)


class AsyncApiClient:
    def __init__(
        self,
        *,
        auth: AuthStrategy | None = None,
        base_url: str | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._auth = auth
        self._client = httpx.AsyncClient(
            base_url=base_url or self._settings.api_base_url,
            timeout=self._settings.api_timeout_s,
            http2=True,
            headers={"Accept": "application/json"},
        )

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def request(
        self,
        method: str,
        url: str,
        *,
        expected_status: int | None = None,
        **kwargs: Any,
    ) -> httpx.Response:
        """Send a request. ``kwargs`` go straight to httpx (params, json, data, files, headers)."""
        retry = self._settings.retry
        headers = {"X-Request-Id": str(uuid.uuid4()), **(kwargs.pop("headers", None) or {})}

        async def send_once() -> httpx.Response:
            request = self._client.build_request(method, url, headers=headers, **kwargs)
            if self._auth:
                await self._auth.apply(request, self._client)
            response = await self._client.send(request)
            log.info("%s %s -> %s", method, request.url, response.status_code)
            _attach_to_allure(request, response)
            return response

        retrying = AsyncRetrying(
            stop=stop_after_attempt(retry.max_attempts),
            wait=wait_exponential(multiplier=retry.backoff_factor, max=10),
            retry=retry_if_exception_type(httpx.TransportError)
            | retry_if_result(lambda r: r.status_code in retry.retry_on_status),
            # When retries run out, return the last response (or raise the last error)
            # instead of tenacity's RetryError, so tests see the real failure.
            retry_error_callback=lambda state: state.outcome.result(),  # type: ignore[union-attr]
        )
        response: httpx.Response = await retrying(send_once)

        if expected_status is not None and response.status_code != expected_status:
            raise AssertionError(
                f"{method} {url}: expected {expected_status}, got {response.status_code}. "
                f"Body: {response.text[:500]}"
            )
        return response

    async def get(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("GET", url, **kwargs)

    async def post(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("POST", url, **kwargs)

    async def put(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("PUT", url, **kwargs)

    async def patch(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("PATCH", url, **kwargs)

    async def delete(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("DELETE", url, **kwargs)

    async def head(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("HEAD", url, **kwargs)


def _attach_to_allure(request: httpx.Request, response: httpx.Response) -> None:
    body = request.content.decode(errors="replace")[:4000] if request.content else ""
    allure.attach(
        f"{request.method} {request.url}\n\n{body}",
        name=f"{request.method} {request.url.path}",
        attachment_type=allure.attachment_type.TEXT,
    )
    allure.attach(
        f"Status: {response.status_code}\n\n{response.text[:4000]}",
        name=f"Response {response.status_code}",
        attachment_type=allure.attachment_type.TEXT,
    )
