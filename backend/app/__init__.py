from dotenv import load_dotenv

load_dotenv()

from flask import Flask
from werkzeug.exceptions import HTTPException

from app.config import Config, parse_frontend_origins
from app.extensions import cors, db, jwt, migrate, socketio


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or Config)
    frontend_origins = parse_frontend_origins(app.config["FRONTEND_URL"])

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": frontend_origins}})
    socketio.init_app(
        app,
        async_mode="eventlet",
        cors_allowed_origins=list(frontend_origins),
    )

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        messages = {
            404: "Rota não encontrada.",
            405: "Método não permitido.",
            413: "A requisição excede o tamanho permitido.",
        }
        return {"message": messages.get(error.code, "Requisição inválida.")}, error.code

    @app.errorhandler(500)
    def handle_internal_error(_error):
        return {"message": "Erro interno do servidor."}, 500

    from app import models  # noqa: F401
    from app.routes import register_routes
    from app.sockets import register_socket_handlers

    register_routes(app)
    register_socket_handlers()
    return app
