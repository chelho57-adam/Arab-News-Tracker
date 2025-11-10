from flask import Flask, render_template

app = Flask(__name__)

@app.get("/")
def index():
    return "Hello"

@app.get("/home")
def home():
    return render_template("home.html", title="Arab News Tracker")

if __name__ == "__main__":
    app.run()