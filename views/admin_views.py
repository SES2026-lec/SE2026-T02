from datetime import date

from flask import Blueprint, redirect, render_template, request, session, url_for

import admin

bp = Blueprint("admin", __name__)


@bp.route("/admin", methods=["GET", "POST"])
def admin_page():
    current_user = session.get("user")
    if not admin.is_admin(current_user):
        return redirect(url_for("home.home"))

    import books
    import crowd
    import seats
    import users

    errors = []
    message = None
    selected_date = request.values.get("date", date.today().isoformat())
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add_book":
            required = ("title", "author", "publisher", "year", "isbn", "shelf")
            values = {key: request.form.get(key, "").strip() for key in required}
            if any(not value for value in values.values()):
                errors.append("本の情報をすべて入力してください")
            elif not values["year"].isdigit():
                errors.append("出版年は数字で入力してください")
            else:
                book_id = books.add_book(
                    values["title"],
                    values["author"],
                    values["publisher"],
                    values["year"],
                    values["isbn"],
                    values["shelf"],
                )
                message = f"本を追加しました（本の番号 {book_id}）"
        elif action == "cancel_reservation":
            if request.form.get("confirm") != "yes":
                errors.append("取り消す場合は確認欄にチェックしてください")
            elif seats.cancel_reservation(
                request.form.get("reservation_id", "")
            ):
                message = "予約を取り消しました"
            else:
                errors.append("予約を取り消せませんでした")
    reservations = seats.get_reservations_by_date(selected_date)
    for reservation in reservations:
        reservation["user"] = users.get_user(reservation["user_id"])
    return render_template(
        "admin.html",
        users=users.list_users(),
        reservations=reservations,
        date=selected_date,
        hourly=crowd.get_crowd_by_hour(date.today().isoformat()),
        errors=errors,
        message=message,
    )
