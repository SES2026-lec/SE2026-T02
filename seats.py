"""席の予約と空席情報（データベース担当）。reservations.csv を読み書きする。"""
import csv
import os
from datetime import datetime

SEATS = (
    [{"seat_id": f"A-{i:02d}", "area": "A", "outlet": True} for i in range(1, 11)]
    + [{"seat_id": f"B-{i:02d}", "area": "B", "outlet": False} for i in range(1, 11)]
)  # 仮の配置

OPEN_TIME = "09:00"   # 仮。公式サイトで確かめて直す
CLOSE_TIME = "20:00"  # 仮

COLUMNS = ["reservation_id", "user_id", "seat_id", "date", "start", "end", "status", "created_at"]


def _path():
    base = os.environ.get("LIBRARY_DATA_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data")
    return os.path.join(base, "reservations.csv")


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


def norm_time(t):
    """'9:00' や '09:00' を 'HH:MM' にそろえる。変な値は None。"""
    try:
        return datetime.strptime(str(t).strip(), "%H:%M").strftime("%H:%M")
    except ValueError:
        return None


def _valid_date(d):
    try:
        datetime.strptime(str(d), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _overlap(s1, e1, s2, e2):
    """重なりの判定：既存の start < 新しい end かつ 新しい start < 既存の end"""
    return s1 < e2 and s2 < e1


def get_seats(date, start, end):
    start, end = norm_time(start) or start, norm_time(end) or end
    active = [r for r in _read() if r["status"] == "reserved" and r["date"] == date]
    result = []
    for s in SEATS:
        reserved = any(r["seat_id"] == s["seat_id"] and _overlap(r["start"], r["end"], start, end)
                       for r in active)
        result.append({"seat_id": s["seat_id"], "area": s["area"],
                       "outlet": s["outlet"], "reserved": reserved})
    return result


def reserve_seat(user_id, seat_id, date, start, end):
    """予約できたら reservation_id、できなければ None を返す。"""
    start, end = norm_time(start), norm_time(end)
    if start is None or end is None or not _valid_date(date):
        return None
    if start >= end:                                   # 開始が終了以降
        return None
    if start < OPEN_TIME or end > CLOSE_TIME:          # 開館時間の外
        return None
    if seat_id not in [s["seat_id"] for s in SEATS]:   # 存在しない席
        return None
    rows = _read()
    for r in rows:
        if r["status"] != "reserved" or r["date"] != date:
            continue
        if not _overlap(r["start"], r["end"], start, end):
            continue
        if r["seat_id"] == seat_id:                    # 同じ席が重なる
            return None
        if str(r["user_id"]) == str(user_id):          # 同じ人が同じ時間にすでに予約
            return None
    new_id = max([int(r["reservation_id"]) for r in rows] + [0]) + 1
    rows.append({"reservation_id": new_id, "user_id": user_id, "seat_id": seat_id,
                 "date": date, "start": start, "end": end, "status": "reserved",
                 "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    _write(rows)
    return new_id


def _public(r):
    return {"reservation_id": int(r["reservation_id"]), "seat_id": r["seat_id"],
            "date": r["date"], "start": r["start"], "end": r["end"], "status": r["status"]}


def get_user_reservations(user_id):
    """その人の予約を新しい順に返す。"""
    mine = [r for r in _read() if str(r["user_id"]) == str(user_id)]
    mine.sort(key=lambda r: (r["created_at"], int(r["reservation_id"])), reverse=True)
    return [_public(r) for r in mine]


def get_reservations_by_date(date):
    """その日のすべての予約（cancelled も含む。数えるときは status を見る）。"""
    out = []
    for r in _read():
        if r["date"] == date:
            d = _public(r)
            d["user_id"] = int(r["user_id"])
            out.append(d)
    return out


def cancel_reservation(reservation_id, user_id=None):
    """取り消して True。user_id を渡したときは本人でなければ False。None なら管理者の取消。"""
    rows = _read()
    for r in rows:
        if str(r["reservation_id"]) == str(reservation_id):
            if user_id is not None and str(r["user_id"]) != str(user_id):
                return False
            r["status"] = "cancelled"
            _write(rows)
            return True
    return False
