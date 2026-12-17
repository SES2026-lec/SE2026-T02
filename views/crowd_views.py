from datetime import datetime

from flask import Blueprint, render_template

import crowd

bp = Blueprint("crowd", __name__)

LEVEL_CLASS = {"空いている": "low", "やや混雑": "mid", "混雑": "high"}


@bp.route("/crowd")
def crowd_page():
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    current = crowd.get_crowd(today, now.strftime("%H:%M"))
    by_hour = crowd.get_crowd_by_hour(today)
    return render_template("crowd.html", now=now.strftime("%H:%M"), current=current,
                           by_hour=by_hour, cls=LEVEL_CLASS)
