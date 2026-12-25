from collections import defaultdict
from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, chat_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[chat_id].add(websocket)

    def disconnect(self, chat_id: int, websocket: WebSocket):
        connections = self.active_connections.get(chat_id)

        if connections:
            connections.discard(websocket)

            if not connections:
                del self.active_connections[chat_id]

    async def broadcast(self, chat_id: int, message: dict):
        connections = self.active_connections.get(chat_id, set())

        disconnected = set()

        for connection in connections.copy():
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)

        for connection in disconnected:
            self.disconnect(chat_id, connection)


manager = ConnectionManager()