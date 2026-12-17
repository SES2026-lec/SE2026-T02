from flask import Blueprint, render_template

bp = Blueprint("admin", __name__)


@bp.route("/admin")
def admin_page():
    return render_template("coming_soon.html", title="管理者画面")
