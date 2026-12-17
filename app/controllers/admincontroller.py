from flask import render_template, redirect, url_for, request,session,flash
from app.controllers.basecontroller import BaseController
from app.models.usermodel import User
from app.controllers.services.mailservice import MailService
from app.controllers.services.tokenservice import TokenService
class AdminController(BaseController):

    def __init__(self):
        self.user_model = User()

    def dashboard(self):
        if not self.is_logged_in():
            return redirect(url_for("user.login"))

        users=self.user_model.count_all()
        listuser=self.user_model.find_all()
        return render_template("dashboard.html",listuser=listuser,count=users)

    def edit_user(self, userid):
        if request.method == "POST":
            name, email, role = self.get_form_data("name", "email", "role")
            password = request.form.get("password", "")

            if not name or not email:
                flash("Name and email are required.", "danger")
                user_data = self.user_model.find_by_id(userid)
                return render_template("edituser.html", user=user_data)

            if role not in ("user", "admin"):
                flash("Invalid role.", "danger")
                user_data = self.user_model.find_by_id(userid)
                return render_template("edituser.html", user=user_data)

            # Create User object and update
            user_obj = User(name=name, email=email, role=role)
            update_password = False
            if password:
                user_obj.set_password(password)
                update_password = True

            user_obj.update(userid, update_password=update_password)
            return self.flash_and_redirect(
                "User updated successfully!", "success", "admin.dashboard"
            )

        user_data = self.user_model.find_by_id(userid)
        if not user_data:
            return self.flash_and_redirect(
                "User not found.", "danger", "admin.dashboard"
            )
        return render_template("edituser.html", user=user_data)
