from flask import Blueprint, render_template

bp = Blueprint("wifi", __name__)


@bp.route("/wifi")
def wifi():
    return render_template("coming_soon.html", title="Wi-Fi案内")
