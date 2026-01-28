import asyncio
from configs.socketio_config import sio
from rag.invoke_rag import yt_chain_invoke, pdf_chain_invoke
from rag.piplines_rag import pdf_embed_chain, yt_embed_chain
from middlewares.socket_auth_middleware import socket_login_required


@sio.event
async def connect(sid, environ, auth):
    if not auth or "user_id" not in auth:
        await sio.disconnect(sid)
        return

    await sio.save_session(sid, {"user_id": auth["user_id"]})

@sio.event
async def disconnect(sid):
    return


@sio.on("rag:upload")
@socket_login_required
async def rag_upload(sid, user_id, data):
    sio.start_background_task(
        rag_embed_task,
        sid,
        user_id,
        data.get("file_name"),
        data.get("source", "pdf")
    )

async def rag_embed_task(sid, user_id, file_name, source):

    try:
        if source == "pdf":
            top_level_stream = await asyncio.to_thread(
                lambda: list(pdf_embed_chain.stream({"file_url": file_name, "user_id": user_id}))
            )
        else:
            top_level_stream = await asyncio.to_thread(
                lambda: list(yt_embed_chain.stream({"url": file_name, "user_id": user_id}))
            )


        for item in top_level_stream:
        
            if hasattr(item, "__iter__") and not isinstance(item, str):
                for chunk in item:
                    await sio.emit(
                        "rag:embed_status",
                        {"content": str(chunk)},
                        to=sid
                    )
            else:
             
                await sio.emit(
                    "rag:embed_status",
                    {"content": str(item)},
                    to=sid
                )

        await sio.emit("rag:embed_done", to=sid)

    except Exception as e:
        await sio.emit(
            "rag:embed_error",
            {"error": str(e)},
            to=sid
        )

# ---------------------------
# QUERY EVENT
# ---------------------------

@sio.on("rag:query")
@socket_login_required
async def rag_query(sid, user_id, data):
    sio.start_background_task(
        rag_run_chain_stream,
        sid,
        user_id,
        data.get("query"),
        data.get("source")
    )


async def rag_run_chain_stream(sid, user_id, query, source):
    """
    Run the RAG chain in a background thread, stream tokens to the client.
    """
    if not user_id:
        await sio.emit("rag:done", to=sid)
        return
   
    if source == "yt":
        tokens = await asyncio.to_thread(
            lambda: yt_chain_invoke({"question": query, "user_id": user_id})
            
        )
    else:
        tokens = await asyncio.to_thread(
            lambda: 
                pdf_chain_invoke({"question": query, "user_id": user_id})
            
        )

    # Ensure each token is JSON-safe
    for token in tokens:
        if not isinstance(token, str):
            token = str(token)
        await sio.emit("rag:token", {"token": token}, to=sid)

    await sio.emit("rag:done", to=sid)
