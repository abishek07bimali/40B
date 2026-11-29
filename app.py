from flask import Flask,render_template

app = Flask(__name__)

@app.route("/")
def home():
    name="abishek"
    msg="welcome to my homepage"
    return render_template("home.html",name=name,msg=msg)

@app.route("/about")
def about():
    return render_template("about.html")
@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/contact")
def contact():
    items = ["Apple", "Banana", "Mango", "Grapes"]
    return render_template("contact.html", items=items)



@app.route("/dashboard/<int:age>")
def dashboard(age):
    
    return f"Hello, {age}! This is my contact website."


if __name__ == "__main__":
    app.run(debug=True)