import os

import requests
from flask import Flask, abort, flash, redirect, render_template, request, url_for

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")

app = Flask(__name__)
app.secret_key = "dev-secret"


def book_from_form():
    return {
        "title": request.form["title"].strip(),
        "author": request.form["author"].strip(),
        "year": int(request.form["year"]),
        "genre": request.form.get("genre", "").strip() or None,
    }


def api_error(response):
    try:
        detail = response.json().get("detail")
    except ValueError:
        detail = None
    if isinstance(detail, list):
        return "; ".join(f"{'.'.join(map(str, d['loc'][1:]))}: {d['msg']}" for d in detail)
    return detail or "Request failed"


@app.get("/")
def index():
    response = requests.get(f"{API_URL}/books", timeout=5)
    return render_template("index.html", books=response.json())


@app.get("/books/<int:book_id>")
def detail(book_id):
    response = requests.get(f"{API_URL}/books/{book_id}", timeout=5)
    if response.status_code == 404:
        abort(404)
    return render_template("detail.html", book=response.json())


@app.route("/books/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        response = requests.post(f"{API_URL}/books", json=book_from_form(), timeout=5)
        if response.status_code == 201:
            flash("Book created")
            return redirect(url_for("index"))
        flash(api_error(response), "error")
        return render_template("form.html", book=request.form, action="Create")
    return render_template("form.html", book={}, action="Create")


@app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
def update(book_id):
    if request.method == "POST":
        response = requests.put(f"{API_URL}/books/{book_id}", json=book_from_form(), timeout=5)
        if response.status_code == 200:
            flash("Book updated")
            return redirect(url_for("detail", book_id=book_id))
        flash(api_error(response), "error")
        return render_template("form.html", book=request.form, action="Update")
    response = requests.get(f"{API_URL}/books/{book_id}", timeout=5)
    if response.status_code == 404:
        abort(404)
    return render_template("form.html", book=response.json(), action="Update")


@app.post("/books/<int:book_id>/delete")
def delete(book_id):
    response = requests.delete(f"{API_URL}/books/{book_id}", timeout=5)
    if response.status_code == 204:
        flash("Book deleted")
    else:
        flash(api_error(response), "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(port=5000, debug=True)
