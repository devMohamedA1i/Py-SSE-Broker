import asyncio

from fastapi.testclient import TestClient

from py_sse_broker import Broker, create_app, format_heartbeat
from py_sse_broker.cli import build_parser


def test_broker_publish_and_replay():
    async def scenario():
        broker = Broker(history_size=3)
        first = await broker.publish("greeting", "hello")
        await broker.publish("greeting", "world")
        queue, replay = broker.subscribe(last_event_id=first.id)
        assert [e.data for e in replay] == ["world"]
        event = await broker.publish("greeting", "again")
        received = await asyncio.wait_for(queue.get(), timeout=1)
        assert received.id == event.id
        broker.unsubscribe(queue)
        assert broker.subscriber_count == 0

    asyncio.run(scenario())


def test_broker_history_limit():
    async def scenario():
        broker = Broker(history_size=2)
        for i in range(4):
            await broker.publish("m", str(i))
        assert [e.data for e in broker.history()] == ["2", "3"]

    asyncio.run(scenario())


def test_event_encoding_and_heartbeat():
    async def scenario():
        broker = Broker()
        event = await broker.publish("note", "line1\nline2")
        assert event.encode() == b"id: 1\nevent: note\ndata: line1\ndata: line2\n\n"
        assert format_heartbeat() == b": heartbeat\n\n"

    asyncio.run(scenario())


def test_api_publish_health():
    app = create_app(Broker(), heartbeat_seconds=1)
    with TestClient(app) as client:
        assert client.get("/health").json()["status"] == "ok"
        r = client.post("/publish", json={"event": "note", "data": "hello"})
        assert r.status_code == 200
        assert r.json()["id"] == 1


def test_cli_defaults():
    args = build_parser().parse_args([])
    assert args.history_size == 1000
    assert args.heartbeat_seconds == 15.0
