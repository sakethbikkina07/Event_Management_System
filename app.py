from flask import Flask, g
from config import Config
from database import init_db
from auth_utils import get_current_user

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY

    # Init DB tables on first run
    with app.app_context():
        init_db()

    # Inject current_user into every template
    @app.context_processor
    def inject_user():
        return dict(current_user=get_current_user())

    # Register blueprints
    from routes.main     import main
    from routes.auth     import auth
    from routes.events   import events
    from routes.admin    import admin
    from routes.payments import payments

    app.register_blueprint(main)
    app.register_blueprint(auth,     url_prefix='/auth')
    app.register_blueprint(events,   url_prefix='/events')
    app.register_blueprint(admin,    url_prefix='/admin')
    app.register_blueprint(payments, url_prefix='/payments')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
