from flask import Blueprint
from app.controllers.usercontroller import UserController

class UserRoutes:
    def __init__(self):
        """Create the blueprint and controller objects."""
        self.bp = Blueprint("user", __name__)
        self.controller = UserController()

    
    def registerBlueprint(self):
        """
        Connect URLs to controller methods.
        """
        self.bp.route("/createusers")(self.controller.createUser)
        self.bp.route("/login")(self.controller.loginUser)
        return self.bp
