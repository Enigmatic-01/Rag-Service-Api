from functools import wraps
from configs.socketio_config import sio

def socket_login_required(handler):
    @wraps(handler)
    async def wrapper(sid, *args, **kwargs):
        session = await sio.get_session(sid)
        user_id = session.get("user_id")

        if not user_id:
            await sio.emit(
                "rag:error",
                {"error": "Unauthorized socket access. Please reconnect."},
                to=sid
            )
            await sio.disconnect(sid)
            return

        return await handler(sid, user_id, *args, **kwargs)

    return wrapper
