import os


def is_admin(user):
    if not user or not user.get("email"):
        return False
    allowed = {
        email.strip().lower()
        for email in os.environ.get("ADMIN_EMAILS", "").split(",")
        if email.strip()
    }
    return user["email"].strip().lower() in allowed
