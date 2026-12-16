from flask import Flask
from flask_mail import Mail
import config
from app.models.database import Database

# Mail object is created here and connected to the app inside create_app().
# Other modules use it with:  from app import mail
mail = Mail()


def create_app():
    # STEP 1: Create the Flask application
    app = Flask(__name__)
    app.secret_key = config.SECRET_KEY

    # Load every UPPERCASE setting from config.py (MAIL_SERVER, MAIL_PORT, ...)
    app.config.from_object(config)

    # STEP 2: Connect Flask-Mail to the app
    mail.init_app(app)

    # STEP 3: Initialize database tables
    with app.app_context():
        Database.create_tables()

    # Register route blueprints using OOP route classes
    from app.routes.userroutes import UserRoutes
    user_routes = UserRoutes()
    app.register_blueprint(user_routes.registerBlueprint())

    # Register route blueprints using OOP route classes
    from app.routes.adminroutes import AdminRoutes
    user_routes = AdminRoutes()
    app.register_blueprint(user_routes.registerBlueprint())

    return app
