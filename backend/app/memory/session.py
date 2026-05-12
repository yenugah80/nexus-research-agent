import json
from typing import Any

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


_IN_MEMORY_STORE: dict[str, list] = {}


class SessionMemory:
    """
    Stores per-session conversation history.
    Uses Redis when available; falls back to in-process dict for dev.
    """

    MAX_TURNS = 20

    def __init__(self, redis_url: str, session_id: str):
        self.session_id = session_id
        self.key = f"nexus:session:{session_id}"
        self._redis_url = redis_url
        self._redis = None

    async def _get_redis(self):
        if not REDIS_AVAILABLE:
            return None
        if self._redis is None:
            try:
                self._redis = await redis.from_url(self._redis_url, decode_responses=True)
                await self._redis.ping()
            except Exception:
                self._redis = None
        return self._redis

    async def get_history(self) -> list[dict[str, Any]]:
        r = await self._get_redis()
        if r:
            raw = await r.get(self.key)
            return json.loads(raw) if raw else []
        return list(_IN_MEMORY_STORE.get(self.key, []))

    async def save_history(self, history: list[dict[str, Any]]) -> None:
        trimmed = history[-self.MAX_TURNS * 2:]
        r = await self._get_redis()
        if r:
            await r.setex(self.key, 3600, json.dumps(trimmed))
        else:
            _IN_MEMORY_STORE[self.key] = trimmed

    async def append_turn(self, user_msg: str, assistant_msg: str) -> None:
        history = await self.get_history()
        history.append({"role": "user", "content": user_msg})
        history.append({"role": "assistant", "content": assistant_msg})
        await self.save_history(history)

    async def clear(self) -> None:
        r = await self._get_redis()
        if r:
            await r.delete(self.key)
        else:
            _IN_MEMORY_STORE.pop(self.key, None)
