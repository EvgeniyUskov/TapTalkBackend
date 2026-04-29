from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json

app = FastAPI()

# room -> set of websockets
rooms: Dict[str, Set[WebSocket]] = {}

# websocket -> room
user_room: Dict[WebSocket, str] = {}

async def broadcast(room: str, message: str):
    if room not in rooms:
        return

    dead = []
    for ws in rooms[room]:
        try:
            await ws.send_text(message)
        except:
            dead.append(ws)
    for ws in dead:
        rooms[room].discard(ws)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # default room
    room = "lobby"
    user_room[websocket] = room
    rooms.setdefault(room, set()).add(websocket)

    await websocket.send_text(
        json.dumps(
            {
                "type": "system",
                "message": "Connected to lobby"
            }
            )
        )

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)

            # JOIN ROOM
            if msg["type"] == "join":
                new_room = msg["room"]

                old_room = user_room.get(websocket)

                if old_room and websocket in rooms.get(old_room, set()):
                    rooms[old_room].remove(websocket)

                user_room[websocket] = new_room
                rooms.setdefault(new_room, set()).add(websocket)

                await websocket.send_text(json.dumps({
                    "type": "system",
                    "message": f"Joined room: {new_room}"
                }))
                print("joined to: ")

            # CHAT MESSAGE
            elif msg["type"] == "message":
                room = user_room.get(websocket, "lobby")

                await broadcast(room, json.dumps({
                    "type": "message",
                    "room": room,
                    "message": msg["message"]
                }))

    except WebSocketDisconnect:
        room = user_room.get(websocket)

        if room and websocket in rooms.get(room, set()):
            rooms[room].remove(websocket)

        user_room.pop(websocket, None)
        
        
        # from fastapi import FastAPI, WebSocket, WebSocketDisconnect
# from ConnectionManager import ConnectionManager

# app = FastAPI()

# manager = ConnectionManager()

# @app.websocket("/ws/{room_id}")
# async def websocket_endpoint(websocket: WebSocket, room_id: str):
#     await manager.connect(websocket, room_id)   
#     await manager.broadcast(f"User joined room {room_id}", room_id)

#     try:
#         while True:
#             data = await websocket.receive_text()
#             await manager.broadcast(f"[{room_id}] {data}", room_id)
#     except WebSocketDisconnect:
#         manager.disconnect(websocket, room_id)
#         await manager.broadcast(f"User left room {room_id}", room_id)
