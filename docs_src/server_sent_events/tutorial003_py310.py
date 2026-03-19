from fastapi import FastAPI
from fastapi.responses import EventSourceResponse
from fastapi.sse import ServerSentEvent

app = FastAPI()

logs = [
    "2025-01-01 INFO  Application started",
    "2025-01-01 DEBUG Connected to database",
    "2025-01-01 WARN  High memory usage detected",
]


@app.get("/logs/stream", response_class=EventSourceResponse)
async def stream_logs():
    for log in logs:
        yield ServerSentEvent(raw_data=log)
