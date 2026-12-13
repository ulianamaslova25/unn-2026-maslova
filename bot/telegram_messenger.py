import asyncio
import json
import urllib.request
from typing import Any

from bot.messenger import Messenger

REQUEST_TIMEOUT = 40


class TelegramMessenger(Messenger):
    def __init__(self, token: str, base_url: str) -> None:
        self._url = f"{base_url.rstrip('/')}/bot{token}"

    async def get_updates(self, **params: object) -> list[dict[str, Any]]:
        response_dict = await self._request("getUpdates", params)
        updates: list[dict[str, Any]] = response_dict["result"]
        return updates

    async def send_message(self, **params: object) -> dict[str, Any]:
        return await self._request("sendMessage", params)

    async def send_sticker(self, **params: object) -> dict[str, Any]:
        return await self._request("sendSticker", params)

    async def answer_callback_query(self, **params: object) -> dict[str, Any]:
        return await self._request("answerCallbackQuery", params)

    async def delete_message(self, **params: object) -> dict[str, Any]:
        return await self._request("deleteMessage", params)

    async def _request(self, method: str, params: dict[str, object]) -> dict[str, Any]:
        request = urllib.request.Request(
            f"{self._url}/{method}",
            data=json.dumps(params).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        def _sync_request() -> dict[str, Any]:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                payload: dict[str, Any] = json.loads(response.read())
            return payload

        # Запускаем блокирующий сетевой запрос в отдельном потоке,
        # чтобы asyncio мог выполнять другие задачи параллельно
        payload = await asyncio.to_thread(_sync_request)

        if not payload.get("ok", False):
            raise RuntimeError(
                payload.get("description", "Telegram API request failed")
            )

        return payload
