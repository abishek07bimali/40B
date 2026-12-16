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
from app.controllers.services.mailservice import MailService
from app.controllers.services.tokenservice import TokenService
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
            if session.get("role") == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("user.dashboard"))

        if request.method == "POST":
            email, password = self.get_form_data("email", "password")
            password = request.form.get("password", "")

            if not email or not password:
                flash("Email and password are required.", "danger")
                return render_template("login.html")

            # Find user by email
            user_data = self.user_model.find_by("email", email)

            if user_data:
                user = User.from_db(user_data)

                if user.check_password(password):

                    # Store user information in session
                    session["user_id"] = user_data["id"]
                    session["user_name"] = user_data["name"]
                    session["role"] = user_data["role"]

                    # Redirect according to role
                    if user_data["role"] == "admin":
                        return self.flash_and_redirect(
                            "Admin login successful!",
                            "success",
                            "admin.dashboard"
                        )

                    elif user_data["role"] == "user":
                        return self.flash_and_redirect(
                            "Login successful!",
                            "success",
                            "user.dashboard"
                        )

                    else:
                        session.clear()
                        flash("Invalid user role.", "danger")

            flash("Invalid email or password.", "danger")

        return render_template("login.html")

    def dashboard(self):
        if not self.is_logged_in():
            return redirect(url_for("user.login"))
        users=self.user_model.count_all()
        return render_template("userdashboard.html",count=users)

    def logout(self):
        session.clear()
        return redirect(url_for("user.login"))

      # ── Profile ─────────────────────────────────────────────

    def profile(self):
        if not self.is_logged_in():
            return redirect(url_for("user.login"))
            
        user_id = self.get_current_user_id()

        if request.method == "POST":
            name, email = self.get_form_data("name", "email")
            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")

            if not name or not email:
                flash("Name and email are required.", "danger")
                user_data = self.user_model.find_by_id(user_id)
                return render_template("profile.html", user=user_data)

            # Check if email is taken by another user
            user_obj = User(name=name, email=email)
            if user_obj.email_exists(exclude_id=user_id):
                flash("Email already taken by another user.", "danger")
                user_data = self.user_model.find_by_id(user_id)
                return render_template("profile.html", user=user_data)

            # Handle password change
            update_password = False
            if new_password:
                if len(new_password) < 6:
                    flash("New password must be at least 6 characters.", "danger")
                    user_data = self.user_model.find_by_id(user_id)
                    return render_template("profile.html", user=user_data)

                # Verify current password
                stored_data = self.user_model.find_by_id(user_id)
                stored_user = User.from_db(stored_data)
                if not stored_user.check_password(current_password):
                    flash("Current password is incorrect.", "danger")
                    user_data = self.user_model.find_by_id(user_id)
                    return render_template("profile.html", user=user_data)

                user_obj.set_password(new_password)
                update_password = True

            user_obj.update_profile(user_id, update_password=update_password)
            session["user_name"] = name
            return self.flash_and_redirect(
                "Profile updated successfully!", "success", "user.profile"
            )

        user_data = self.user_model.find_by_id(user_id)
        return render_template("profile.html", user=user_data)

    # ── Forgot Password ─────────────────────────────────────

    def forgot_password(self):
        if self.is_logged_in():
            return redirect(url_for("user.dashboard"))

        if request.method == "POST":
            (email,) = self.get_form_data("email")

            if not email:
                flash("Please enter your email.", "danger")
                return render_template("forgot_password.html")

            user_data = self.user_model.find_by("email", email)

            if user_data:
                token = TokenService.generate_reset_token(user_data)
                reset_url = url_for("user.reset_password", token=token, _external=True)
                sent = MailService.send_reset_email(
                    user_data["email"], reset_url, name=user_data["name"]
                )
                if not sent:
                    flash("Could not send email right now. Please try again later.", "danger")
                    return render_template("forgot_password.html")

            # Same message whether the email exists or not,
            # so nobody can use this page to discover registered emails.
            return self.flash_and_redirect(
                "If that email is registered, a reset link has been sent. Check your inbox.",
                "info",
                "user.login",
            )

        return render_template("forgot_password.html")

    # ── Reset Password (link from email) ────────────────────

    def reset_password(self, token):
        user_data = TokenService.verify_reset_token(token, self.user_model)
        if not user_data:
            return self.flash_and_redirect(
                "Reset link is invalid or has expired.", "danger", "user.forgot_password"
            )

        if request.method == "POST":
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")

            if len(password) < 6:
                flash("Password must be at least 6 characters.", "danger")
                return render_template("reset_password.html", token=token)

            if password != confirm:
                flash("Passwords do not match.", "danger")
                return render_template("reset_password.html", token=token)

            user = User()
            user.set_password(password)
            user.update_password(user_data["id"])

            return self.flash_and_redirect(
                "Password reset successful! Please login.", "success", "user.login"
            )

        return render_template("reset_password.html", token=token)
