"""混雑状況の確認（データベース担当）。seats.py だけを使い、reservations.csv は直接読まない。"""
import seats


def _level(rate):
    if rate < 0.4:
        return "空いている"
    if rate < 0.8:
        return "やや混雑"
    return "混雑"


def get_crowd(date, time):
    """その時刻に使われている席の数から混雑度を返す。"""
    time = seats.norm_time(time) or time
    used_seats = {r["seat_id"] for r in seats.get_reservations_by_date(date)
                  if r["status"] == "reserved" and r["start"] <= time < r["end"]}
    total = len(seats.SEATS)
    used = len(used_seats)
    rate = round(used / total, 2) if total else 0
    return {"used": used, "total": total, "rate": rate, "level": _level(rate)}


def get_crowd_by_hour(date):
    """開館から閉館まで1時間ごとの混雑度。"""
    first = int(seats.OPEN_TIME.split(":")[0])
    last = int(seats.CLOSE_TIME.split(":")[0])
    out = []
    for h in range(first, last):
        t = f"{h:02d}:00"
        c = get_crowd(date, t)
        out.append({"time": t, "rate": c["rate"], "level": c["level"]})
    return out
