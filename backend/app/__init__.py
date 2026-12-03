from dotenv import load_dotenv

load_dotenv()

from flask import Flask

from app.config import Config
from app.extensions import cors, db, jwt, migrate, socketio


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or Config)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["FRONTEND_URL"]}})
    socketio.init_app(
        app,
        async_mode="eventlet",
        cors_allowed_origins=app.config["FRONTEND_URL"],
    )

    from app import models  # noqa: F401
    from app.routes import register_routes
    from app.sockets import register_socket_handlers

    register_routes(app)
    register_socket_handlers()
    return app
