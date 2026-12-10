"""
=============================================================
  OOP Concept: INHERITANCE & POLYMORPHISM (Auth Controller)
=============================================================
  - AuthController INHERITS from BaseController.
  - It gets all helper methods (get_form_data, is_logged_in)
    from the parent FOR FREE — no need to rewrite them!
  - Each method in this class handles one authentication task.
=============================================================
"""
from flask import render_template, redirect, url_for, request,session,flash
from app.controllers.basecontroller import BaseController
from app.models.usermodel import User
class UserController(BaseController):
    """
    Handles authentication: login, register, logout, dashboard, profile.
    Inherits from BaseController:
      - get_form_data()
      - is_logged_in()
      - get_current_user_id()
      - flash_and_redirect()
    """
    def __init__(self):
        """
        Create the User model object.
        The controller USES the model — this is called Composition.
        (One object contains another object.)
        """
        self.user_model = User()

    # ── Home: Redirect to login ─────────────────────────────

    def home(self):
        return redirect(url_for("user.login"))

    # ── Login ───────────────────────────────────────────────
    def login(self):
        if self.is_logged_in():
            return redirect(url_for("user.dashboard"))

        if request.method == "POST":
            email, password = self.get_form_data("email", "password")
            password = request.form.get("password", "")  # Don't strip password

            if not email or not password:
                flash("Email and password are required.", "danger")
                return render_template("login.html")

            # Use the User model to find the user
            user_data = self.user_model.find_by("email", email)

            if user_data:
                # Build a User object from database data
                user = User.from_db(user_data)
                if user.check_password(password):
                    session["user_id"] = user_data["id"]
                    session["user_name"] = user_data["name"]
                    session["role"] = user_data["role"]
                    return self.flash_and_redirect(
                        "Login successful!", "success", "user.dashboard"
                    )

            flash("Invalid email or password.", "danger")

        return render_template("login.html")

    def dashboard(self):
        if not self.is_logged_in():
            return redirect(url_for("user.login"))

        users=self.user_model.count_all()
        listuser=self.user_model.find_all()
        return render_template("dashboard.html",listuser=listuser,count=users)

    def logout(self):
        session.clear()
        return redirect(url_for("user.login"))