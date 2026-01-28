import socketio
import os
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*", 
    client_manager=socketio.AsyncRedisManager(os.environ.get("REDIS_URL"))
)