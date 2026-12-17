from flask import Blueprint, render_template

bp = Blueprint("map", __name__)


@bp.route("/map")
def floor_map():
    return render_template("coming_soon.html", title="館内マップ")
