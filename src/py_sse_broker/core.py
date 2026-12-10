"""In-process Server-Sent Events broker with replay."""

from __future__ import annotations

import asyncio
import time
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BrokerEvent:
    id: int
    event: str
    data: str
    timestamp: float = 0.0

    def encode(self):
        lines = [f"id: {self.id}", f"event: {self.event}"]
        lines.extend(f"data: {line}" for line in self.data.splitlines() or [""])
        return ("\n".join(lines) + "\n\n").encode()


class Broker:
    def __init__(self, history_size=1000):
        if history_size < 1:
            raise ValueError("history_size must be positive")
        self.history_size = int(history_size)
        self._events = deque(maxlen=self.history_size)
        self._next_id = 1
        self._subscribers = set()
        self._lock = asyncio.Lock()

    async def publish(self, event, data):
        async with self._lock:
            item = BrokerEvent(self._next_id, str(event), str(data), time.time())
            self._next_id += 1
            self._events.append(item)
            for queue in list(self._subscribers):
                queue.put_nowait(item)
            return item

    def subscribe(self, last_event_id=None):
        queue = asyncio.Queue()
        replay = []
        if last_event_id is not None:
            try:
                start = int(last_event_id)
            except (TypeError, ValueError) as exc:
                raise ValueError("last_event_id must be an integer") from exc
            replay = [e for e in self._events if e.id > start]
        self._subscribers.add(queue)
        return queue, replay

    def unsubscribe(self, queue):
        self._subscribers.discard(queue)

    @property
    def subscriber_count(self):
        return len(self._subscribers)

    def history(self, after_id=None, limit=None):
        items = list(self._events)
        if after_id is not None:
            items = [e for e in items if e.id > int(after_id)]
        if limit is not None:
            items = items[-int(limit) :]
        return items
