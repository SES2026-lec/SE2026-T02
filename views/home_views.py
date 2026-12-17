from flask import Blueprint, render_template

bp = Blueprint("home", __name__)


@bp.route("/")
def home():
    return render_template("coming_soon.html", title="ホームページ")
