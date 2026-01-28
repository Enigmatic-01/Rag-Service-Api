from flask import Flask
from flask_session import Session
from configs.app_config import APPCONFIG
from routes.auth_routes import auth
import routes.rag_routes
from dotenv import load_dotenv
from configs.socketio_config import sio
import os
import socketio
from asgiref.wsgi import WsgiToAsgi
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
app.config.from_object(APPCONFIG)

API_PREFIX = os.getenv("API_PREFIX")
CORS(
    app,
    supports_credentials=True,
)
Session(app=app)

app.register_blueprint(auth, url_prefix=f"{API_PREFIX}/auth")


flask_asgi_app = WsgiToAsgi(app)
asgi_app = socketio.ASGIApp(
    sio,
    other_asgi_app=flask_asgi_app
)

if __name__ == "__main__":  
    import uvicorn
    uvicorn.run(
        "app:asgi_app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )
