from flask import Blueprint, render_template

bp = Blueprint("study", __name__)


@bp.route("/study")
def study_page():
    return render_template("coming_soon.html", title="学習時間記録")
