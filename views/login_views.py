from flask import Blueprint, render_template

bp = Blueprint("login", __name__)


@bp.route("/login")
def login():
    return render_template("coming_soon.html", title="ログイン")


@bp.route("/logout")
def logout():
    return render_template("coming_soon.html", title="ログアウト")
