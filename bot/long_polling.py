import asyncio
import logging
from typing import Any

from bot.dispatcher import Dispatcher
from bot.messenger import Messenger

RETRY_DELAY = 1

logger = logging.getLogger(__name__)


def _handle_task_done(
    task: asyncio.Task[Any], background_tasks: set[asyncio.Task[Any]]
) -> None:
    background_tasks.discard(task)
    if not task.cancelled() and task.exception() is not None:
        logger.error(
            "Unhandled exception in task: %s",
            task.exception(),
            exc_info=task.exception(),
        )


async def poll_once(
    dispatcher: Dispatcher,
    messenger: Messenger,
    offset: int,
    background_tasks: set[asyncio.Task[Any]] | None = None,
) -> int:
    updates = await messenger.get_updates(
        offset=offset,
        limit=10,
        timeout=30,
        allowed_updates=["message", "callback_query"],
    )
    if updates:
        offset = max(u["update_id"] for u in updates) + 1
        for update in updates:
            if background_tasks is not None:
                task = asyncio.create_task(dispatcher.dispatch(update))
                background_tasks.add(task)
                task.add_done_callback(lambda t: _handle_task_done(t, background_tasks))
            else:
                await dispatcher.dispatch(update)
    return offset


async def start_long_polling(dispatcher: Dispatcher, messenger: Messenger) -> None:
    offset = 0
    background_tasks: set[asyncio.Task[Any]] = set()

    try:
        while True:
            try:
                offset = await poll_once(
                    dispatcher, messenger, offset, background_tasks
                )
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Polling failed, retrying in %s s", RETRY_DELAY)
                await asyncio.sleep(RETRY_DELAY)
    finally:
        if background_tasks:
            await asyncio.gather(*background_tasks, return_exceptions=True)
