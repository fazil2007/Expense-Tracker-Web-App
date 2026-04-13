from flask import Flask, render_template, request, redirect, session
import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = "secret123"

FILE = "data.csv"

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "fazil" and password == "2007":
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid login"

    return render_template("login.html")


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


# ---------- HOME ----------
@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")

    if os.path.exists(FILE):
        df = pd.read_csv(FILE)
    else:
        df = pd.DataFrame(columns=["Category", "Amount", "Date"])

    return render_template("index.html", data=df.to_dict(orient="records"))


# ---------- ADD ----------
@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:
        return redirect("/login")

    category = request.form["category"]
    amount = request.form["amount"]

    try:
        amount = float(amount)
    except:
        return redirect("/")

    date = datetime.now().strftime("%Y-%m-%d")

    new = pd.DataFrame([[category, amount, date]],
                       columns=["Category", "Amount", "Date"])

    if os.path.exists(FILE):
        new.to_csv(FILE, mode='a', header=False, index=False)
    else:
        new.to_csv(FILE, index=False)

    return redirect("/")


# ---------- DELETE ----------
@app.route("/delete/<int:index>")
def delete(index):
    if "user" not in session:
        return redirect("/login")

    df = pd.read_csv(FILE)
    df = df.drop(index)
    df.to_csv(FILE, index=False)

    return redirect("/")


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    if not os.path.exists(FILE):
        return render_template("dashboard.html", total=0, count=0, top="N/A")

    df = pd.read_csv(FILE)

    if len(df) == 0:
        return render_template("dashboard.html", total=0, count=0, top="N/A")

    total = df["Amount"].sum()
    count = len(df)
    top = df.groupby("Category")["Amount"].sum().idxmax()

    return render_template("dashboard.html",
                           total=total,
                           count=count,
                           top=top)


# ---------- CHART ----------
@app.route("/chart")
def chart():
    if "user" not in session:
        return redirect("/login")

    df = pd.read_csv(FILE)

    if not os.path.exists("static"):
        os.makedirs("static")

    summary = df.groupby("Category")["Amount"].sum()

    plt.figure()
    summary.plot(kind="pie", autopct="%1.1f%%")
    plt.title("Expense Chart")

    plt.savefig("static/chart.png")
    plt.close()

    return redirect("/static/chart.png")


# ---------- SEARCH ----------
@app.route("/search", methods=["POST"])
def search():
    if "user" not in session:
        return redirect("/login")

    keyword = request.form.get("keyword", "").lower()

    df = pd.read_csv(FILE)
    filtered = df[df["Category"].str.lower().str.contains(keyword)]

    return render_template("index.html",
                           data=filtered.to_dict(orient="records"))


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=False)
