from flask import Blueprint
from app.controllers.admincontroller import AdminController
from app.auth import admin_required

class AdminRoutes:
    def __init__(self):
        """Create the blueprint and controller objects."""
        self.bp = Blueprint("admin", __name__)
        self.controller = AdminController()

    
    def registerBlueprint(self):
        """
        Connect URLs to controller methods.
        """
        self.bp.route("/dashboards")(admin_required(self.controller.dashboard))
        self.bp.route("/users/edit/<int:userid>", methods=["GET", "POST"])(admin_required(self.controller.edit_user))  # NEW
        # self.bp.route("/users/edit/<int:userid>", methods=["GET", "POST"])(admin_required(self.controller.edit_user))  # NEW

        return self.bp  