# py-sse-broker

Server-Sent Events pub/sub broker with heartbeats, Last-Event-ID resume, bounded replay history, and graceful subscriber cleanup.

Built in Python for FastAPI and modern backend engineering—production-ready, async-friendly, and tested offline without external services.

## Problem

SSE streams drop on network changes. Clients need numbered events so they can resume without missing messages or receiving duplicates. This broker assigns monotonic IDs, replays missed events, and emits heartbeats to keep proxies from closing idle connections.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the broker:

```bash
py-sse-broker --port 8080 --heartbeat-seconds 15
```

3. Publish and subscribe:

```bash
curl -s localhost:8080/publish -H 'Content-Type: application/json' -d '{"event":"note","data":"hello"}'
curl -sN localhost:8080/events
```

## Architecture

`Broker.publish` appends to a bounded deque and fans out to subscriber queues. On connect, `Last-Event-ID` (header or query) selects replay events before live delivery. The FastAPI stream yields encoded events, emits heartbeat comments on timeout, and unsubscribes in a finally block when clients disconnect.

## Usage

```python
import asyncio
from py_sse_broker import Broker

broker = Broker(history_size=1000)
queue, replay = broker.subscribe(last_event_id="42")
asyncio.run(broker.publish("note", "hello"))
```

CLI flags: `--host`, `--port`, `--history-size`, and `--heartbeat-seconds`.

## License

Apache-2.0. See [LICENSE](LICENSE).
