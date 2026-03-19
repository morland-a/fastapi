"""Server-Sent Events (SSE) support for FastAPI."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterator
from typing import Any

from starlette.responses import StreamingResponse


class EventSourceResponse(StreamingResponse):
    """A streaming response that sends Server-Sent Events.

    Use this as the ``response_class`` for generator endpoints that should
    produce a ``text/event-stream`` response.
    """

    media_type = "text/event-stream"

    def __init__(self, content: Any, status_code: int = 200, **kwargs: Any) -> None:
        # Set SSE-specific headers
        super().__init__(content=content, status_code=status_code, **kwargs)
        self.headers["cache-control"] = "no-cache"
        self.headers["x-accel-buffering"] = "no"


class ServerSentEvent:
    """Represents a single Server-Sent Event.

    Args:
        data: The event data. Will be JSON-encoded (unless ``raw_data`` is used).
        event: The event type name.
        id: The event ID. Must not contain null characters.
        retry: Reconnection time in milliseconds (must be a non-negative integer).
        comment: A comment line (sent as ``: <comment>``).
        raw_data: Raw string data sent as-is, without JSON encoding. Mutually
            exclusive with ``data``.
    """

    def __init__(
        self,
        data: Any = None,
        *,
        event: str | None = None,
        id: str | None = None,
        retry: int | None = None,
        comment: str | None = None,
        raw_data: str | None = None,
    ) -> None:
        if data is not None and raw_data is not None:
            raise ValueError("Cannot set both 'data' and 'raw_data'.")
        if id is not None and "\0" in id:
            raise ValueError("SSE 'id' field must not contain null characters.")
        if retry is not None:
            if not isinstance(retry, int) or isinstance(retry, bool):
                raise ValueError("SSE 'retry' must be an integer.")
            if retry < 0:
                raise ValueError("SSE 'retry' must be a non-negative integer.")
        self.data = data
        self.event = event
        self.id = id
        self.retry = retry
        self.comment = comment
        self.raw_data = raw_data

    def encode(self) -> bytes:
        """Encode the event to SSE wire format bytes."""
        lines: list[str] = []

        if self.comment is not None:
            # Comment lines: ": <comment>"
            for line in self.comment.splitlines():
                lines.append(f": {line}")

        if self.event is not None:
            lines.append(f"event: {self.event}")

        if self.id is not None:
            lines.append(f"id: {self.id}")

        if self.retry is not None:
            lines.append(f"retry: {self.retry}")

        if self.raw_data is not None:
            for line in self.raw_data.splitlines():
                lines.append(f"data: {line}")
        elif self.data is not None:
            serialized = json.dumps(self.data, ensure_ascii=False)
            for line in serialized.splitlines():
                lines.append(f"data: {line}")

        # Each event is terminated by a blank line
        output = "\n".join(lines) + "\n\n"
        return output.encode("utf-8")
