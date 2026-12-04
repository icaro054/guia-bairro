def register_routes(app):
    from app.routes.auth import auth_bp
    from app.routes.checkin_reviews import checkin_reviews_bp
    from app.routes.chats import chats_bp
    from app.routes.establishments import establishments_bp
    from app.routes.posts import posts_bp
    from app.routes.users import users_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(establishments_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(checkin_reviews_bp)
    app.register_blueprint(chats_bp)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}, 200
