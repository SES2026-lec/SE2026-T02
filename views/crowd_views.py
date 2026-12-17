from flask import Blueprint, render_template

bp = Blueprint("crowd", __name__)


@bp.route("/crowd")
def crowd_page():
    return render_template("coming_soon.html", title="混雑状況")
