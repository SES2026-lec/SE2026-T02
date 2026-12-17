from datetime import datetime, timedelta

from flask import Blueprint, render_template, request, url_for
from werkzeug.routing import BuildError

import seats

bp = Blueprint("seats", __name__)


def _default_times():
    """今から1時間（開館時間内に収める）"""
    now = datetime.now()
    start = now.strftime("%H:00")
    end = (now.replace(minute=0) + timedelta(hours=1)).strftime("%H:%M")
    if start < seats.OPEN_TIME or end > seats.CLOSE_TIME or end <= start:
        start, end = seats.OPEN_TIME, "10:00"
    return start, end


@bp.route("/seats")
def seats_page():
    d_start, d_end = _default_times()
    date = request.args.get("date") or datetime.now().strftime("%Y-%m-%d")
    start = seats.norm_time(request.args.get("start", d_start)) or d_start
    end = seats.norm_time(request.args.get("end", d_end)) or d_end
    rows = seats.get_seats(date, start, end)
    for s in rows:
        s["reserve_url"] = None
        if not s["reserved"]:
            try:  # 予約ページ（別担当）がまだ無くても、この画面は動く
                s["reserve_url"] = url_for("reservation.reserve", seat_id=s["seat_id"])
            except BuildError:
                pass
    return render_template("seats.html", seats=rows, date=date, start=start, end=end,
                           open_time=seats.OPEN_TIME, close_time=seats.CLOSE_TIME)
