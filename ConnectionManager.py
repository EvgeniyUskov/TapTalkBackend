from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List, Dict

class ConnectionManager:
    def __init__(self):
        # room_id -> список соединений
        self.active_connections: Dict[str, List[WebSocket]] = {}
        print("connections reactivated")

    async def connect(
        self, 
        websocket: WebSocket,
        room_id: str
    ):
        print("111")
        await websocket.accept()
        if room_id not in self.active_connections:
            self.active_connections[room_id] = []
        self.active_connections[room_id].append(websocket)
        print("connected to room")

    def disconnect(
        self, 
        websocket: WebSocket,
        room_id: str
    ):
        self.active_connections[room_id].remove(websocket)
        if not self.active_connections[room_id]:
            del self.active_connections[room_id]  # чистим пустые комнаты
        print("disconnected")

    async def broadcast(
        self, message: str, room_id: str):
        for connection in self.active_connections.get(room_id, []):
            await connection.send_text(message)
        print("message sent")