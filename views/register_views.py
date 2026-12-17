from flask import Blueprint, redirect, render_template, request, url_for

import users


bp = Blueprint("register", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    name = ""
    email = ""
    errors = []
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")
        if password != password_confirm:
            errors.append("パスワード（確認）が一致しません")
        else:
            result = users.register_user(name, email, password)
            if result["ok"]:
                return redirect(url_for("login.login", registered=1))
            errors.extend(result["errors"])

    return render_template("register.html", name=name, email=email, errors=errors)
