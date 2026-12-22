"""
Conversation state for the messaging channels.

Uses Redis when it is reachable. Otherwise it keeps sessions in this process's
memory, so that a conversation still advances in local development.
"""

import json
import logging
import os
import time
from typing import Dict, Tuple

import redis

logger = logging.getLogger(__name__)

SESSION_TTL_SECONDS = 3600


class SessionStore:
    def __init__(self, prefix: str):
        self.prefix = prefix
        self._memory: Dict[str, Tuple[float, str]] = {}
        self._redis = None
        try:
            client = redis.Redis.from_url(
                os.getenv("REDIS_URL") or "redis://localhost:6379/0",
                decode_responses=True,
                socket_connect_timeout=1,
                socket_timeout=1,
            )
            client.ping()
            self._redis = client
        except Exception as e:
            logger.warning(
                "Redis not available, %s sessions are kept in memory: %s", prefix, e
            )

    def get(self, user: str) -> dict:
        """Return the saved session, or an empty one"""
        key = f"{self.prefix}:{user}"
        if self._redis:
            try:
                data = self._redis.get(key)
                return json.loads(data) if data else {}
            except redis.RedisError as e:
                logger.error("Error reading session from Redis: %s", e)

        expires_at, data = self._memory.get(key, (0.0, "{}"))
        return json.loads(data) if expires_at > time.monotonic() else {}

    def save(self, user: str, session: dict) -> None:
        key = f"{self.prefix}:{user}"
        data = json.dumps(session)
        if self._redis:
            try:
                self._redis.setex(key, SESSION_TTL_SECONDS, data)
                return
            except redis.RedisError as e:
                logger.error("Error saving session to Redis: %s", e)

        now = time.monotonic()
        self._memory = {k: v for k, v in self._memory.items() if v[0] > now}
        self._memory[key] = (now + SESSION_TTL_SECONDS, data)
