from flask import Flask

app = Flask(__name__)

@app.route("/")
def index():
    return "Hello!"
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("calculadora.html")

if __name__ == "__main__":
    app.run()