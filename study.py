"""学習時間記録・休憩通知（データベース担当）。study_logs.csv を読み書きする。"""
import csv
import os
from datetime import datetime, timedelta

BREAK_AFTER_MIN = 50   # 学習を始めてからこの分数で休憩を知らせる
BREAK_LENGTH_MIN = 10  # おすすめの休憩の長さ

COLUMNS = ["log_id", "user_id", "start", "end"]
FMT = "%Y-%m-%d %H:%M:%S"


def _path():
    base = os.environ.get("LIBRARY_DATA_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data")
    return os.path.join(base, "study_logs.csv")


def _read():
    if not os.path.exists(_path()):      # ファイルがなければ見出し行から作る
        _write([])
    with open(_path(), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _write(rows):
    os.makedirs(os.path.dirname(_path()), exist_ok=True)
    with open(_path(), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def _active_row(rows, user_id):
    for r in rows:
        if str(r["user_id"]) == str(user_id) and not r["end"]:
            return r
    return None


def _seconds(start, end):
    return int((datetime.strptime(end, FMT) - datetime.strptime(start, FMT)).total_seconds())


def _minutes(start, end):
    return _seconds(start, end) // 60


def format_duration(seconds):
    """秒数を「1時間2分3秒」「3分5秒」「42秒」の形の文字列にする。"""
    h, rest = divmod(int(seconds), 3600)
    m, sec = divmod(rest, 60)
    if h:
        return f"{h}時間{m}分{sec}秒"
    if m:
        return f"{m}分{sec}秒"
    return f"{sec}秒"


def start_study(user_id):
    """学習の開始を記録する。すでに学習中なら何もしない。"""
    rows = _read()
    if _active_row(rows, user_id):
        return
    new_id = max([int(r["log_id"]) for r in rows] + [0]) + 1
    rows.append({"log_id": new_id, "user_id": user_id,
                 "start": datetime.now().strftime(FMT), "end": ""})
    _write(rows)


def end_study(user_id):
    """学習の終了を記録し、学習した分数を返す。学習中でなければ None。"""
    rows = _read()
    r = _active_row(rows, user_id)
    if r is None:
        return None
    r["end"] = datetime.now().strftime(FMT)
    _write(rows)
    return _minutes(r["start"], r["end"])


def get_active_study(user_id):
    """学習中なら開始日時の文字列、そうでなければ None。"""
    r = _active_row(_read(), user_id)
    return r["start"] if r else None


def get_study_summary(user_id):
    """今日・今週（月曜から）の合計分数と、直近10件の記録。終わった記録だけ数える。"""
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    monday = (now - timedelta(days=now.weekday())).strftime("%Y-%m-%d")
    done = [r for r in _read() if str(r["user_id"]) == str(user_id) and r["end"]]
    done.sort(key=lambda r: r["start"], reverse=True)
    today_sec = sum(_seconds(r["start"], r["end"]) for r in done if r["start"][:10] == today)
    week_sec = sum(_seconds(r["start"], r["end"]) for r in done if r["start"][:10] >= monday)
    logs = [{"start": r["start"], "end": r["end"], "minutes": _minutes(r["start"], r["end"]),
             "seconds": _seconds(r["start"], r["end"]),
             "duration": format_duration(_seconds(r["start"], r["end"]))}
            for r in done[:10]]
    # today / week / minutes は仕様どおり「分」。画面用に秒と文字列も付ける
    return {"today": today_sec // 60, "week": week_sec // 60, "logs": logs,
            "today_seconds": today_sec, "week_seconds": week_sec,
            "today_text": format_duration(today_sec), "week_text": format_duration(week_sec)}
