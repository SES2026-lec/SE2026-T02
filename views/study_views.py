from flask import Blueprint, redirect, render_template, session, url_for

import study

bp = Blueprint("study", __name__)


def _user_id():
    """ログイン中なら user_id、未ログインなら None（ログイン状態は session["user"]）"""
    user = session.get("user")
    return user["user_id"] if user else None


@bp.route("/study")
def study_page():
    uid = _user_id()
    if uid is None:
        return redirect(url_for("login.login"))
    return render_template("study.html", active=study.get_active_study(uid),
                           summary=study.get_study_summary(uid),
                           break_after=study.BREAK_AFTER_MIN,
                           break_length=study.BREAK_LENGTH_MIN)


@bp.route("/study/start", methods=["POST"])
def study_start():
    uid = _user_id()
    if uid is None:
        return redirect(url_for("login.login"))
    study.start_study(uid)
    return redirect(url_for("study.study_page"))


@bp.route("/study/end", methods=["POST"])
def study_end():
    uid = _user_id()
    if uid is None:
        return redirect(url_for("login.login"))
    study.end_study(uid)
    return redirect(url_for("study.study_page"))
