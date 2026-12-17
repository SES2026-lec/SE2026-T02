from datetime import datetime

from flask import (
    Blueprint,
    flash,
    get_flashed_messages,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import seats


bp = Blueprint("reservation", __name__)
_PENDING_RESERVATION_KEY = "reservation_pending"
_PENDING_CANCELLATION_KEY = "reservation_cancellation_pending"


def _normalize_reservation(date_value, start_value, end_value):
    errors = []
    try:
        reservation_date = datetime.strptime(date_value, "%Y-%m-%d").strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        reservation_date = ""
        errors.append("日付を正しく選択してください")

    start = seats.norm_time(start_value)
    end = seats.norm_time(end_value)
    if start is None or end is None:
        errors.append("開始時刻と終了時刻を正しく選択してください")
    elif start >= end:
        errors.append("終了時刻は開始時刻より後にしてください")
    elif start < seats.OPEN_TIME or end > seats.CLOSE_TIME:
        errors.append(
            f"予約時間は開館時間（{seats.OPEN_TIME}〜{seats.CLOSE_TIME}）内で指定してください"
        )

    return {
        "date": reservation_date,
        "start": start or "",
        "end": end or "",
    }, errors


def _render_reservation_form(date_value, start_value, end_value, selected_seat_id, errors):
    reservation, validation_errors = _normalize_reservation(
        date_value, start_value, end_value
    )
    errors = list(dict.fromkeys([*errors, *validation_errors]))
    available_seats = []
    if not validation_errors:
        available_seats = [
            seat
            for seat in seats.get_seats(
                reservation["date"], reservation["start"], reservation["end"]
            )
            if not seat["reserved"]
        ]

    return render_template(
        "reserve.html",
        step="form",
        reservation=reservation,
        available_seats=available_seats,
        selected_seat_id=selected_seat_id or "",
        errors=errors,
        message=None,
    )


def _reservation_is_upcoming(reservation):
    try:
        start = datetime.strptime(
            f"{reservation['date']} {reservation['start']}", "%Y-%m-%d %H:%M"
        )
    except (KeyError, TypeError, ValueError):
        return False
    return start >= datetime.now()


def _find_user_reservation(user_id, reservation_id):
    return next(
        (
            reservation
            for reservation in seats.get_user_reservations(user_id)
            if str(reservation["reservation_id"]) == str(reservation_id)
        ),
        None,
    )


def _render_history(errors=None, confirm_cancel=None):
    user_id = session["user"]["user_id"]
    reservations = seats.get_user_reservations(user_id)
    upcoming = [
        reservation
        for reservation in reservations
        if reservation["status"] == "reserved"
        and _reservation_is_upcoming(reservation)
    ]
    past = [
        reservation
        for reservation in reservations
        if reservation["status"] == "reserved"
        and not _reservation_is_upcoming(reservation)
    ]
    cancelled = [
        reservation
        for reservation in reservations
        if reservation["status"] == "cancelled"
    ]
    messages = get_flashed_messages()
    return render_template(
        "history.html",
        upcoming=upcoming,
        past=past,
        cancelled=cancelled,
        confirm_cancel=confirm_cancel,
        errors=errors or [],
        message=messages[-1] if messages else None,
    )


@bp.route("/reserve", methods=["GET", "POST"])
def reserve():
    if "user" not in session:
        return redirect(url_for("login.login"))

    today = datetime.now().strftime("%Y-%m-%d")
    default_start = seats.OPEN_TIME
    default_end = "10:00"

    if request.method == "GET":
        date_value = request.args.get("date", today)
        start_value = request.args.get("start", default_start)
        end_value = request.args.get("end", default_end)
        selected_seat_id = request.args.get("seat_id", "")
        errors = []
        if selected_seat_id:
            reservation, validation_errors = _normalize_reservation(
                date_value, start_value, end_value
            )
            if not validation_errors:
                available_seats = seats.get_seats(
                    reservation["date"], reservation["start"], reservation["end"]
                )
                selected_seat = next(
                    (
                        seat
                        for seat in available_seats
                        if seat["seat_id"] == selected_seat_id
                    ),
                    None,
                )
                if selected_seat is None:
                    errors.append("指定された席は見つかりません")
                elif selected_seat["reserved"]:
                    errors.append("選択した席はその時間に予約されています")
        return _render_reservation_form(
            date_value, start_value, end_value, selected_seat_id, errors
        )

    action = request.form.get("action", "")
    date_value = request.form.get("date", "")
    start_value = request.form.get("start", "")
    end_value = request.form.get("end", "")
    seat_id = request.form.get("seat_id", "")
    reservation, errors = _normalize_reservation(date_value, start_value, end_value)

    if action == "back":
        session.pop(_PENDING_RESERVATION_KEY, None)
        return _render_reservation_form(
            date_value, start_value, end_value, seat_id, errors
        )

    if action == "confirm":
        session.pop(_PENDING_RESERVATION_KEY, None)
        if not errors:
            available_seats = seats.get_seats(
                reservation["date"], reservation["start"], reservation["end"]
            )
            selected_seat = next(
                (seat for seat in available_seats if seat["seat_id"] == seat_id),
                None,
            )
            if selected_seat is None:
                errors.append("席を選択してください")
            elif selected_seat["reserved"]:
                errors.append("選択した席はその時間に予約されています")
        if errors:
            return _render_reservation_form(
                date_value, start_value, end_value, seat_id, errors
            )

        pending = {
            **reservation,
            "seat_id": seat_id,
            "user_id": session["user"]["user_id"],
        }
        session[_PENDING_RESERVATION_KEY] = pending
        return render_template(
            "reserve.html",
            step="confirm",
            reservation=pending,
            available_seats=[],
            selected_seat_id=seat_id,
            errors=[],
            message=None,
        )

    if action == "reserve":
        pending = session.get(_PENDING_RESERVATION_KEY)
        if (
            errors
            or not pending
            or pending.get("user_id") != session["user"]["user_id"]
            or any(
                pending.get(key) != value
                for key, value in {
                    **reservation,
                    "seat_id": seat_id,
                }.items()
            )
        ):
            errors.append("予約内容を確認してから、もう一度お試しください")
            return _render_reservation_form(
                date_value, start_value, end_value, seat_id, errors
            )

        reservation_id = seats.reserve_seat(
            session["user"]["user_id"],
            seat_id,
            reservation["date"],
            reservation["start"],
            reservation["end"],
        )
        session.pop(_PENDING_RESERVATION_KEY, None)
        if reservation_id is None:
            return _render_reservation_form(
                date_value,
                start_value,
                end_value,
                seat_id,
                ["その時間は埋まっています"],
            )
        flash(f"予約が完了しました（予約番号 {reservation_id}）")
        return redirect(url_for("reservation.history"))

    return _render_reservation_form(
        date_value,
        start_value,
        end_value,
        seat_id,
        ["予約内容を確認してください"],
    )


@bp.route("/history", methods=["GET", "POST"])
def history():
    if "user" not in session:
        return redirect(url_for("login.login"))

    if request.method == "GET":
        return _render_history()

    action = request.form.get("action", "")
    reservation_id = request.form.get("reservation_id", "")
    user_id = session["user"]["user_id"]

    if action == "cancel_back":
        session.pop(_PENDING_CANCELLATION_KEY, None)
        return _render_history()

    reservation = _find_user_reservation(user_id, reservation_id)
    if reservation is None or reservation["status"] != "reserved":
        return _render_history(["予約が見つからないか、取消できません"])
    if not _reservation_is_upcoming(reservation):
        return _render_history(["過去の予約は取り消せません"])

    if action == "cancel_confirm":
        session[_PENDING_CANCELLATION_KEY] = {
            "reservation_id": str(reservation["reservation_id"]),
            "user_id": user_id,
        }
        return _render_history(confirm_cancel=reservation)

    if action == "cancel":
        pending = session.get(_PENDING_CANCELLATION_KEY)
        if (
            not pending
            or pending.get("user_id") != user_id
            or pending.get("reservation_id") != str(reservation["reservation_id"])
        ):
            return _render_history(["取消内容を確認してから、もう一度お試しください"])

        session.pop(_PENDING_CANCELLATION_KEY, None)
        if not seats.cancel_reservation(reservation["reservation_id"], user_id):
            return _render_history(["予約を取り消せませんでした"])
        flash("予約を取り消しました")
        return redirect(url_for("reservation.history"))

    return _render_history(["操作を確認してください"])
