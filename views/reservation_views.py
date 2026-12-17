from flask import Blueprint, render_template

bp = Blueprint("reservation", __name__)


@bp.route("/reserve")
def reserve():
    return render_template("coming_soon.html", title="予約")


@bp.route("/history")
def history():
    return render_template("coming_soon.html", title="予約履歴")
