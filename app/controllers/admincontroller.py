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
