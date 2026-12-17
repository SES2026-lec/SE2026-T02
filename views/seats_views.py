from flask import Blueprint, render_template

bp = Blueprint("seats", __name__)


@bp.route("/seats")
def seats_page():
    return render_template("coming_soon.html", title="空席情報")
