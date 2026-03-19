"""Tutorial 002: SSE with full ServerSentEvent control (event, id, retry, comment)."""

from fastapi import FastAPI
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
async def stream_items():
    yield ServerSentEvent(comment="stream of item updates")
    for idx, item in enumerate(items, start=1):
        yield ServerSentEvent(
            data=item.model_dump(),
            event="item_update",
            id=str(idx),
            retry=5000,
        )
