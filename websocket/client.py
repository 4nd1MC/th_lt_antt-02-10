#!/usr/bin/env python3
import asyncio
import websockets

# Uses the "websockets" module which ships with tornado >= 6? No.
# To avoid extra deps, we'll implement a tiny client using tornado.websocket? Simpler: use 'websocket-client'.
# But the lab asked for Tornado server + Python clients receiving messages.
# We'll implement an asyncio websockets client to keep it simple.
# Install with: pip install websockets

URL = "ws://127.0.0.1:8888/ws"

async def run():
    async with websockets.connect(URL) as ws:
        print(f"Connected to {URL}")
        async for msg in ws:
            print(f"Received: {msg}")

if __name__ == "__main__":
    asyncio.run(run())
