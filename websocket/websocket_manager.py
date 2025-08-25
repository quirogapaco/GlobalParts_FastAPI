from typing import List, Any
from fastapi import WebSocket

Mensaje = Any

class WebSocketManager:
    _instance = None 

    def __new__(cls, *args, **kwargs):
        if not cls._instance: 
            cls._instance = super(WebSocketManager, cls).__new__(cls, *args, **kwargs)
            cls._instance.active_connections: List[WebSocket] = []  
        return cls._instance  

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket) 

    async def broadcast(self, message: Mensaje):
        for connection in self.active_connections: 
            await connection.send_json(message)  
