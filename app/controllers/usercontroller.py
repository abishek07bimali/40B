from flask import  render_template

class UserController:
    def __init__(self):
        pass
    def createUser(self):
        return render_template("about.html")

    def loginUser(self):
        return "user login page!1"