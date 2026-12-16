from flask import Blueprint
from app.controllers.usercontroller import UserController
from app.auth import login_required,admin_required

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
        
        self.bp.route("/dashboard")(login_required(self.controller.dashboard))
        self.bp.route("/logout")(self.controller.logout)
        self.bp.route("/forgot-password", methods=["GET", "POST"])(self.controller.forgot_password)
        self.bp.route("/reset-password/<token>", methods=["GET", "POST"])(self.controller.reset_password)
        self.bp.route("/profile", methods=["GET", "POST"])(login_required(self.controller.profile))

        return self.bp
