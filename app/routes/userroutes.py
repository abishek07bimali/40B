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
        self.bp.route("/")(self.controller.home)
        self.bp.route("/login",methods=["GET", "POST"])(self.controller.login)
        
        self.bp.route("/dashboard")(self.controller.dashboard)
        self.bp.route("/logout")(self.controller.logout)
        self.bp.route("/profile", methods=["GET", "POST"])(self.controller.profile)

        return self.bp
