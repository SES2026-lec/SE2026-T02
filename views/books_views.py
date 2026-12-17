from flask import Blueprint, render_template

bp = Blueprint("books", __name__)


@bp.route("/search")
def search():
    return render_template("coming_soon.html", title="書籍検索")


@bp.route("/books/<book_id>")
def book_detail(book_id):
    return render_template("coming_soon.html", title="本の詳細")
