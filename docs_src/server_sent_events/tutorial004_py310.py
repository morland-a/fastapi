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
async def stream_items(last_event_id: Annotated[int | None, Header()] = None):
    start = 0
    if last_event_id is not None:
        start = last_event_id + 1
    for i in range(start, len(items)):
        yield ServerSentEvent(data=items[i].model_dump(), id=str(i))
