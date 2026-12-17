import os

from flask import Flask

from views.admin_views import bp as admin_bp
from views.books_views import bp as books_bp
from views.crowd_views import bp as crowd_bp
from views.home_views import bp as home_bp
from views.login_views import bp as login_bp
from views.map_views import bp as map_bp
from views.profile_views import bp as profile_bp
from views.register_views import bp as register_bp
from views.reservation_views import bp as reservation_bp
from views.seats_views import bp as seats_bp
from views.study_views import bp as study_bp
from views.wifi_views import bp as wifi_bp

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-me-in-setup")

for blueprint in [
    home_bp,
    login_bp,
    profile_bp,
    register_bp,
    books_bp,
    reservation_bp,
    map_bp,
    wifi_bp,
    seats_bp,
    crowd_bp,
    study_bp,
    admin_bp,
]:
    app.register_blueprint(blueprint)

if __name__ == "__main__":
    app.run(debug=True)
