import csv
import os
import re
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash


_FIELDS = ("user_id", "name", "email", "password_hash", "created_at")
_DATA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "users.csv"
)


def _ensure_users_file():
    os.makedirs(os.path.dirname(_DATA_PATH), exist_ok=True)
    if not os.path.exists(_DATA_PATH) or os.path.getsize(_DATA_PATH) == 0:
        with open(_DATA_PATH, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=_FIELDS)
            writer.writeheader()


def _read_users():
    _ensure_users_file()
    with open(_DATA_PATH, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def _write_users(rows):
    with open(_DATA_PATH, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def _valid_password(password):
    return (
        len(password) >= 8
        and re.search(r"[A-Za-z]", password) is not None
        and re.search(r"[0-9]", password) is not None
    )


def _validate_name_and_email(name, email):
    errors = []
    if not name:
        errors.append("氏名を入力してください")
    elif len(name) > 50:
        errors.append("氏名は50文字以内で入力してください")

    if not email:
        errors.append("メールアドレスを入力してください")
    elif re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is None:
        errors.append("メールアドレスの形式が正しくありません")
    return errors


def register_user(name, email, password):
    name = (name or "").strip()
    email = (email or "").strip().lower()
    errors = _validate_name_and_email(name, email)
    if not _valid_password(password or ""):
        errors.append("パスワードは英字と数字を含む8文字以上で入力してください")

    users = _read_users()
    if email and any((user.get("email") or "").strip().lower() == email for user in users):
        errors.append("このメールアドレスはすでに登録されています")
    if errors:
        return {"ok": False, "errors": errors}

    user_ids = [int(user["user_id"]) for user in users if user.get("user_id", "").isdigit()]
    users.append(
        {
            "user_id": str(max(user_ids, default=0) + 1),
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
    )
    _write_users(users)
    return {"ok": True}


def login_user(email, password):
    email = (email or "").strip().lower()
    for user in _read_users():
        if (user.get("email") or "").strip().lower() == email and check_password_hash(
            user.get("password_hash", ""), password or ""
        ):
            return {
                "user_id": int(user["user_id"]),
                "name": user["name"],
                "email": user["email"],
            }
    return None


def get_user(user_id):
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return None
    for user in _read_users():
        if user.get("user_id", "").isdigit() and int(user["user_id"]) == user_id:
            return {
                "user_id": user_id,
                "name": user["name"],
                "email": user["email"],
                "created_at": user["created_at"],
            }
    return None


def update_profile(user_id, current_password, name=None, new_password=None):
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return {"ok": False, "errors": ["ユーザーが見つかりません"]}

    users = _read_users()
    user = next(
        (
            row
            for row in users
            if row.get("user_id", "").isdigit() and int(row["user_id"]) == user_id
        ),
        None,
    )
    if user is None:
        return {"ok": False, "errors": ["ユーザーが見つかりません"]}
    if not check_password_hash(user.get("password_hash", ""), current_password or ""):
        return {"ok": False, "errors": ["現在のパスワードが違います"]}

    errors = []
    if name is not None:
        name = name.strip()
        if not name:
            errors.append("氏名を入力してください")
        elif len(name) > 50:
            errors.append("氏名は50文字以内で入力してください")
    if new_password:
        if not _valid_password(new_password):
            errors.append("パスワードは英字と数字を含む8文字以上で入力してください")
    if errors:
        return {"ok": False, "errors": errors}

    if name is not None:
        user["name"] = name
    if new_password:
        user["password_hash"] = generate_password_hash(new_password)
    _write_users(users)
    return {"ok": True}


def list_users():
    return [
        {
            "user_id": int(user["user_id"]),
            "name": user["name"],
            "email": user["email"],
            "created_at": user["created_at"],
        }
        for user in _read_users()
        if user.get("user_id", "").isdigit()
    ]
