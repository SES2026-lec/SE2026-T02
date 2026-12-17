from flask import Blueprint, render_template

bp = Blueprint("profile", __name__)


@bp.route("/profile")
def profile():
    return render_template("coming_soon.html", title="プロフィール設定")
