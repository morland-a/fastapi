"""Tutorial 004: SSE with Last-Event-ID resumption support."""

from typing import Annotated

from fastapi import FastAPI, Header
from fastapi.responses import EventSourceResponse
from fastapi.sse import ServerSentEvent
from pydantic import BaseModel

app = FastAPI()


class Item(BaseModel):
    name: str
    description: str | None = None


items = [
    Item(name="Plumbus", description="A multi-purpose household device."),
    Item(name="Portal Gun", description="A portal opening device."),
    Item(name="Meeseeks Box", description="A box that summons a Meeseeks."),
]


@app.get("/items/stream", response_class=EventSourceResponse)
async def stream_items(
    last_event_id: Annotated[int | None, Header()] = None,
):
    start_index = 0
    if last_event_id is not None:
        # Resume from the event after last_event_id
        start_index = last_event_id + 1

    for idx in range(start_index, len(items)):
        item = items[idx]
        yield ServerSentEvent(
            data=item.model_dump(),
            id=str(idx),
        )
