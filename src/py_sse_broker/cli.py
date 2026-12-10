"""CLI for py-sse-broker."""

from __future__ import annotations

import argparse

import uvicorn

from . import __version__
from .app import create_app
from .core import Broker


def build_parser():
    p = argparse.ArgumentParser(
        prog="py-sse-broker",
        description="Run an SSE pub/sub broker with heartbeats and resume support.",
    )
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--history-size", type=int, default=1000)
    p.add_argument("--heartbeat-seconds", type=float, default=15.0)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    app = create_app(Broker(args.history_size), args.heartbeat_seconds)
    uvicorn.run(app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
