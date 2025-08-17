import asyncio
import websockets

async def handler(websocket, path=None):
    print(f"Client connected from {websocket.remote_address}")

