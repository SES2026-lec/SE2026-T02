from datetime import datetime, timedelta

from flask import Blueprint, render_template, request

import seats

bp = Blueprint("map", __name__)
_SHELVES = (
    "A-1", "A-2", "A-3", "B-2", "B-3", "B-4", "B-5", "C-1", "D-1",
    "E-2", "F-1", "F-2", "G-1", "H-1", "I-1",
)


@bp.route("/map")
def floor_map():
    now = datetime.now().replace(second=0, microsecond=0)
    end = now + timedelta(minutes=1)
    reservation_status = {
        seat["seat_id"]: seat["reserved"]
        for seat in seats.get_seats(
            now.strftime("%Y-%m-%d"), now.strftime("%H:%M"), end.strftime("%H:%M")
        )
    }

    areas = {}
    for seat in seats.SEATS:
        area_seats = areas.setdefault(seat["area"], [])
        area_seats.append(
            {
                **seat,
                "reserved": reservation_status.get(seat["seat_id"], False),
            }
        )

    return render_template(
        "map.html",
        areas=areas,
        shelves=_SHELVES,
        selected_shelf=request.args.get("shelf", "").strip(),
        checked_at=now.strftime("%H:%M"),
    )
