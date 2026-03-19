from __future__ import annotations

from typing import Any


class ServerSentEvent:
    """Represents a single Server-Sent Event with optional fields."""

    __slots__ = ("comment", "data", "event", "id", "raw_data", "retry")

    def __init__(
        self,
        *,
        data: Any = None,
        raw_data: str | None = None,
        event: str | None = None,
        id: str | None = None,
        retry: int | None = None,
        comment: str | None = None,
    ) -> None:
        if data is not None and raw_data is not None:
            raise ValueError("Cannot set both 'data' and 'raw_data'")
        if id is not None and "\0" in id:
            raise ValueError("SSE 'id' field must not contain null characters")
        if retry is not None:
            if not isinstance(retry, int) or isinstance(retry, bool):
                raise ValueError("SSE 'retry' must be a non-negative integer")
            if retry < 0:
                raise ValueError("SSE 'retry' must be a non-negative integer")
        self.data = data
        self.raw_data = raw_data
        self.event = event
        self.id = id
        self.retry = retry
        self.comment = comment
