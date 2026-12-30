from flask import Blueprint, render_template

import wifi as wifi_data

bp = Blueprint("wifi", __name__)


@bp.route("/wifi")
def wifi():
    info = wifi_data.get_wifi_info()
    return render_template("wifi.html", info=info)
