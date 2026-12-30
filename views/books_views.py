from flask import Blueprint, abort, render_template, request

import books

bp = Blueprint("books", __name__)


@bp.route("/search", methods=["GET"])
def search():
    keyword = request.args.get("q", "")
    results = books.search_books(keyword)
    return render_template("search.html", keyword=keyword, results=results)


@bp.route("/books/<book_id>")
def book_detail(book_id):
    book = books.get_book(book_id)
    if book is None:
        abort(404)
    return render_template("book.html", book=book)
