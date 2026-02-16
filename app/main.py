from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List
import json
import asyncio
import uvicorn  # <--- Make sure to import uvicorn
from app.mqtt import MQTTClient
from app.schemas import TelemetryPacket

app = FastAPI(title="Square1 BESS API")


# --- WebSocket Manager ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.latest_data: dict = None

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        if self.latest_data:
            await websocket.send_json(self.latest_data)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, data: dict):
        self.latest_data = data
        # Iterate over a COPY of the list [:] to safely remove items during iteration
        for connection in self.active_connections[:]:
            try:
                await connection.send_json(data)
            except Exception:
                # Now it is safe to remove
                self.active_connections.remove(connection)


manager = ConnectionManager()


# --- Bridge Logic ---
def mqtt_callback(data: dict):
    try:
        # Use valid_data.model_dump() for Pydantic v2
        # Use valid_data.dict() if you are on Pydantic v1
        valid_data = TelemetryPacket(**data)

        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(
                manager.broadcast(valid_data.model_dump()),
                loop
            )
    except Exception as e:
        print(f"Validation Error: {e}")


# --- App Lifecycle ---
mqtt_client = MQTTClient(on_message_callback=mqtt_callback)
loop = None


@app.on_event("startup")
async def startup_event():
    global loop
    loop = asyncio.get_event_loop()
    mqtt_client.start()


@app.on_event("shutdown")
async def shutdown_event():
    mqtt_client.stop()


# --- Endpoints ---
@app.get("/")
async def root():
    return {"status": "online", "system": "Square1-AI BESS"}


@app.get("/telemetry/latest")
async def get_latest_snapshot():
    return manager.latest_data or {"error": "No data received yet"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# --- ENTRY POINT ---
if __name__ == "__main__":
    # This allows you to run the file directly via: python main.py
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)