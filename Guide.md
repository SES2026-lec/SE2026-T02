# 自習室アプリ 開発ガイド（Copilot用・Blueprint版）

このファイルは、チーム全員が VS Code の Copilot に渡して自分の担当を作るためのものです。
Copilot Chat にこのファイルを添付し、「このガイドの **〇〇ブランチ**（例：`register`）を実装して」と頼んでください。

> Copilot への注意：ここに書かれたファイル名・関数名・Blueprint 名・CSVの列・URL・テンプレートの書き方は、チームで決めた約束です。名前を変えたり、担当以外のファイルを書き換えたりしないでください。まだできていない機能の関数は、このガイドに書かれた形で呼び出してください。画面のルートは、ブランチごとの Blueprint（`views/` のファイル）に書きます。

---

## 1. アプリの概要

- 八王子市中央図書館の自習室を使う人向けのWebアプリ
- 利用者の困りごと：席が空いていない、必要な本をすぐ見つけたい、無線LANを使いたい、勉強に集中したい
- 使うもの：Python 3、Flask（Blueprint でブランチごとに画面を分ける）、標準の `csv` モジュール（データはCSVファイルに保存する）
- 起動：`pip install flask` → `python app.py` → http://127.0.0.1:5000/

## 2. 担当と項目の一覧

| 担当 | 項目 | ブランチ |
|---|---|---|
| ① UI・デザイン | ホームページ | `home` |
| | ログイン画面 | `login` |
| | プロフィール設定 | `profile` |
| ② 利用者機能 | ユーザー登録画面 | `register` |
| | 書籍検索、本のデータ表示 | `books` |
| | 予約確認、予約履歴画面、予約取消 | `reservation` |
| | 館内マップ | `map` |
| | WIFI設定 | `wifi` |
| ③ データベース | データベース設計 | `data` |
| | 空席情報 | `seats` |
| | 混雑状況確認 | `crowd` |
| | 学習時間記録、休憩通知 | `study` |
| ④ システム・管理者 | 管理者画面 | `admin` |

## 3. ファイル構成

```
team02/
├── .gitignore                 ← register：__pycache__ などを GitHub に上げないための設定
├── app.py                     ← register：Flask の作成と、全ブランチの Blueprint の登録だけ
├── users.py                   ← register：登録・ログイン・プロフィールのデータ処理
├── books.py                   ← books：書籍の検索・表示のデータ処理
├── seats.py                   ← seats：座席・予約のデータ処理
├── crowd.py                   ← crowd：混雑状況の計算
├── study.py                   ← study：学習時間の記録・休憩通知の設定
├── wifi.py                    ← wifi：無線LANの案内の内容
├── admin.py                   ← admin：管理者かどうかの判定
├── views/                     ← 画面のルート。ブランチごとの Blueprint
│   ├── __init__.py            ← register：空のファイル
│   ├── home_views.py          ← home
│   ├── login_views.py         ← login
│   ├── profile_views.py       ← profile
│   ├── register_views.py      ← register
│   ├── books_views.py         ← books
│   ├── reservation_views.py   ← reservation
│   ├── map_views.py           ← map
│   ├── wifi_views.py          ← wifi
│   ├── seats_views.py         ← seats
│   ├── crowd_views.py         ← crowd
│   ├── study_views.py         ← study
│   └── admin_views.py         ← admin
├── data/                      ← data：CSVファイル
│   ├── users.csv
│   ├── books.csv
│   ├── reservations.csv
│   └── study_logs.csv
├── static/
│   └── notify.js              ← study：休憩通知
├── templates/
│   ├── coming_soon.html       ← register：各機能ができるまでの「準備中」画面
│   ├── home.html              ← home
│   ├── login.html             ← login
│   ├── profile.html           ← profile
│   ├── register.html          ← register
│   ├── search.html            ← books：検索と結果一覧
│   ├── book.html              ← books：本の詳細
│   ├── reserve.html           ← reservation：予約の入力と確認
│   ├── history.html           ← reservation：予約履歴と取消
│   ├── map.html               ← map
│   ├── wifi.html              ← wifi
│   ├── seats.html             ← seats：空席情報
│   ├── crowd.html             ← crowd
│   ├── study.html             ← study
│   └── admin.html             ← admin
├── docs/
│   ├── database.md            ← data：データベース設計の説明
│   └── setup.md               ← 起動と管理者設定
└── tests/
    └── test_app.py            ← アプリの主要フローのテスト
```

| ブランチ | 担当ファイル |
|---|---|
| home | views/home_views.py, templates/home.html |
| login | views/login_views.py, templates/login.html |
| profile | views/profile_views.py, templates/profile.html |
| register | users.py, app.py, views/__init__.py, views/（全ブランチの仮のファイル）, templates/register.html, templates/coming_soon.html, .gitignore |
| books | books.py, views/books_views.py, templates/search.html, templates/book.html |
| reservation | views/reservation_views.py, templates/reserve.html, templates/history.html |
| map | views/map_views.py, templates/map.html |
| wifi | wifi.py, views/wifi_views.py, templates/wifi.html |
| data | data/*.csv（見出し行と見本データ）, docs/database.md |
| seats | seats.py, views/seats_views.py, templates/seats.html |
| crowd | crowd.py, views/crowd_views.py, templates/crowd.html |
| study | study.py, views/study_views.py, templates/study.html, static/notify.js |
| admin | admin.py, views/admin_views.py, templates/admin.html, tests/test_app.py |

## 4. 全員が守る約束

### 4.1 担当範囲
- 自分の担当ファイルだけを作る・書き換える
- 画面のルートは、自分の `views/<ブランチ名>_views.py` の中に書く。ほかのブランチの views ファイルは触らない
- `app.py` は register が作る。ほかのブランチは `app.py` を変更しない。全ブランチの Blueprint の登録は最初から済んでいるので、自分の views ファイルを書けばそのまま動く
- 各機能ができるまでは、views ファイルの仮のルートが「準備中」画面（`coming_soon.html`）を出す。自分の機能ができたら、その仮のルートを書き換える。Blueprint 名・URL・関数名は変えない。必要に応じて `methods=["GET", "POST"]` に変えたり、自分の Blueprint の中に送信専用のサブURL（例：取消用・学習開始/終了用）を追加したりしてよい
  ```python
  from flask import Blueprint, render_template

  bp = Blueprint("books", __name__)


  @bp.route("/search", methods=["GET"])
  def search():
      return render_template("coming_soon.html", title="書籍検索")  # 仮：books ブランチが書き換える
  ```
- 自分の views ファイルの先頭で、必要なものを import してよい（ほかのブランチの関数も普通に import する）
- CSVを直接読み書きしてよいのは、そのCSVの持ち主の .py だけ（下の表）。ほかの人は関数を呼び出す

| CSV | 読み書きする .py |
|---|---|
| users.csv | users.py |
| books.csv | books.py |
| reservations.csv | seats.py |
| study_logs.csv | study.py |

### 4.2 データの形
- CSVは UTF-8、1行目は見出し行。ファイルがなければ見出し行から作る
- 読み書きは `csv.DictReader` / `csv.DictWriter` を使う
- CSVのパスは各 .py の場所を基準にする：`os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ファイル名.csv")`
  - views ファイルは CSV を直接読まない。データは必ず持ち主の .py の関数から取る
- 日付は `2026-12-16`、時刻は `14:30`、日時は `2026-12-16 14:30`
- ID（user_id, book_id, reservation_id, log_id）は1からの連番の整数。関数から返すときは int にする

### 4.3 ログイン状態
- ログイン中のユーザーは `session["user"]` に `{"user_id": 番号, "name": "氏名", "email": "メール"}` の形で入っている
- app.py の土台（Flaskの作成、`app.secret_key`、Blueprint の登録、`if __name__ == "__main__": app.run(debug=True)`）は register ブランチが作る。ほかのブランチは書き足さない
- ログインが必要な画面は、関数の最初で確かめる。ログイン画面への移動は endpoint 名で書く
  ```python
  from flask import redirect, session, url_for

  if "user" not in session:
      return redirect(url_for("login.login"))
  ```

### 4.4 URL と endpoint

Blueprint の名前はブランチ名。endpoint（`url_for` で使う名前）は `ブランチ名.関数名` になる。

| URL | Blueprint（ブランチ） | 関数名（endpoint） | 画面 | ログイン |
|---|---|---|---|---|
| `/` | home | `home.home` | ホームページ | 不要 |
| `/login` | login | `login.login` | ログイン | 不要 |
| `/logout` | login | `login.logout` | ログアウトして `/` へ | — |
| `/register` | register | `register.register` | ユーザー登録 | 不要 |
| `/profile` | profile | `profile.profile` | プロフィール設定 | 必要 |
| `/search` | books | `books.search` | 書籍検索 | 不要 |
| `/books/<book_id>` | books | `books.book_detail` | 本の詳細 | 不要 |
| `/reserve` | reservation | `reservation.reserve` | 予約の入力と確認 | 必要 |
| `/history` | reservation | `reservation.history` | 予約履歴と取消 | 必要 |
| `/map` | map | `map.floor_map` | 館内マップ | 不要 |
| `/wifi` | wifi | `wifi.wifi` | 無線LANの案内 | 不要 |
| `/seats` | seats | `seats.seats_page` | 空席情報 | 不要 |
| `/crowd` | crowd | `crowd.crowd_page` | 混雑状況 | 不要 |
| `/study` | study | `study.study_page` | 学習時間記録 | 必要 |
| `/admin` | admin | `admin.admin_page` | 管理者画面 | 管理者のみ |

- Blueprint を作るときに `url_prefix` は付けない。上の URL をそのまま `@bp.route` に書く

### 4.5 画面の書き方
- テンプレートは1枚で完結させ、CSSはそのファイルの `<style>` の中に書く（共通のCSSファイルや base.html は使わない）
- リンクは URL を直接書かず `url_for` で書く（例：`{{ url_for("books.search") }}`）
- 色はこの6色だけを使う

| 用途 | 色 |
|---|---|
| 見出し・ボタン・ヘッダー | `#0d47a1` |
| 強調の背景 | `#e3f2fd` |
| ページの背景 | `#eef2f7` |
| 文字 | `#222222` |
| 成功のお知らせ | 背景 `#e8f5e9`、文字 `#1b5e20` |
| エラー | 背景 `#fdecea`、文字 `#b71c1c` |

- どの画面も、一番上に同じヘッダーを置く。青い帯に「八王子市中央図書館 自習室アプリ」（`home.home` へのリンク）とメニュー
  - メニュー：ホーム `home.home`、空席 `seats.seats_page`、混雑 `crowd.crowd_page`、検索 `books.search`、マップ `map.floor_map`、Wi-Fi `wifi.wifi`
  - ログイン中（`session.user` がある）：「〇〇さん」、予約履歴 `reservation.history`、学習記録 `study.study_page`、プロフィール `profile.profile`、ログアウト `login.logout`
  - 未ログイン：ログイン `login.login`、登録 `register.register`
- 本文は白いカード（角丸 12px、薄い影）に入れ、ページの中央に置く
- エラーはテンプレートに `errors`（文字列のリスト）、完了のお知らせは `message`（文字列）として渡し、カードの上に表示する
- ボタンは `#0d47a1` の塗り。取消など元に戻せない操作のボタンはエラーの赤
- 文言はすべて日本語。`<meta name="viewport" content="width=device-width, initial-scale=1">` を入れ、スマートフォンでも崩れないようにする

### 4.6 セキュリティ
- パスワードは `werkzeug.security` の `generate_password_hash` で保存し、`check_password_hash` で照合する。平文で保存しない
- 入力値はJinja2の自動エスケープに任せる（`|safe` を使わない）
- 予約の取消など「ほかの人のデータ」を変える処理は、本人か管理者かを必ず確かめる

### 4.7 Blueprint の約束
- 自分の views ファイルの中で `bp = Blueprint("ブランチ名", __name__)` と書き、変数名は必ず `bp` にする（app.py が `bp` を import して登録する）
- 関数の中の画面の移動・リンクは `url_for("ブランチ名.関数名")` で書く。引数がある場合は `url_for("books.book_detail", book_id=本のID)` のように書く
- 新しく別の Blueprint や別ファイルを作らない。画面は必ず自分の `views/<ブランチ名>_views.py` の中に書く

---

## 5. ① UI・デザイン担当

### home（ホームページ）
- 担当ファイル：`views/home_views.py`、`templates/home.html`
- 関数：`home`（endpoint `home.home`）
- 未ログイン：アプリの紹介文、「ログイン」「新規登録」ボタン、今の混雑状況（`crowd.get_crowd`）
- ログイン中：「〇〇さん、こんにちは」、今の混雑状況、今日の自分の予約（`seats.get_user_reservations`）、各機能へのカード型リンク
- crowd・seats がまだマージされていない間は、その欄に「準備中」と表示する（home_views.py の先頭で `import crowd` と `import seats` を try で囲み、ImportError なら None にする）

**受け入れ条件**
- [ ] ログインの有無で表示が変わる
- [ ] 混雑状況と今日の予約が出る

### login（ログイン画面）
- 担当ファイル：`views/login_views.py`、`templates/login.html`
- 関数：`login`（endpoint `login.login`）、`logout`（endpoint `login.logout`）
- `/login`：メールとパスワード。`users.login_user` が辞書を返したら `session["user"]` に入れて `home.home` へ。None なら「メールアドレスかパスワードが違います」
- `?registered=1` で開かれたら「登録が完了しました。ログインしてください」と表示
- `/logout`：`session` から user を消して `home.home` へ
- 「はじめての方は登録」で `register.register` へのリンク

**受け入れ条件**
- [ ] 正しい組み合わせでログインでき、違えばエラーが出る
- [ ] ログアウトするとメニューが未ログインの形に戻る

### profile（プロフィール設定）
- 担当ファイル：`views/profile_views.py`、`templates/profile.html`
- 関数：`profile`（endpoint `profile.profile`）
- `/profile`：今の氏名とメールを表示（`users.get_user`）
- 氏名の変更、パスワードの変更（今のパスワード＋新しいパスワード＋確認）を `users.update_profile` で行う
- 氏名を変えたら `session["user"]["name"]` も新しくする

**受け入れ条件**
- [ ] 氏名を変えるとヘッダーの名前も変わる
- [ ] 今のパスワードが違うと変更できない
- [ ] 変更後のパスワードでログインできる

---

## 6. ② 利用者機能担当

### register（ユーザー登録画面）

**users.py の関数**（ほかのブランチもこれを呼び出す）
```python
register_user(name, email, password)
# 登録する。{"ok": True} か {"ok": False, "errors": ["エラー文", ...]} を返す

login_user(email, password)
# 合えば {"user_id": 番号, "name": "氏名", "email": "メール"}、違えば None を返す

get_user(user_id)
# {"user_id": 番号, "name": "氏名", "email": "メール", "created_at": "日時"} か None を返す

update_profile(user_id, current_password, name=None, new_password=None)
# 今のパスワードが合えば氏名・パスワードを変える。{"ok": True} か {"ok": False, "errors": [...]} を返す

list_users()
# 全員の [{"user_id", "name", "email", "created_at"}, ...] を返す（パスワードは含めない）
```

**入力チェック**
- 氏名：必須、50文字以内
- メール：必須、形式チェック、小文字にそろえて保存。登録済みなら「このメールアドレスはすでに登録されています」
- パスワード：英字と数字を含む8文字以上
- パスワード（確認）：一致しないときは views 側で「パスワード（確認）が一致しません」

**app.py の土台**（register が作る）
- Flask の作成、`app.secret_key`、全ブランチの Blueprint の登録、`if __name__ == "__main__": app.run(debug=True)` を書く
- 全ブランチの Blueprint（`views/*_views.py`）を import して登録する。`views/__init__.py` は空のファイルにする
- 各 views ファイルの仮のルートを用意する（`coming_soon.html` を出す）。関数名は `home`, `login`, `logout`, `profile`, `search`, `book_detail`, `reserve`, `history`, `floor_map`, `wifi`, `seats_page`, `crowd_page`, `study_page`, `admin_page`。`register` 自身は本実装を書く。これでホームのリンクからどの機能にも飛べる

```python
import os

from flask import Flask

from views.home_views import bp as home_bp
from views.login_views import bp as login_bp
from views.profile_views import bp as profile_bp
from views.register_views import bp as register_bp
from views.books_views import bp as books_bp
from views.reservation_views import bp as reservation_bp
from views.map_views import bp as map_bp
from views.wifi_views import bp as wifi_bp
from views.seats_views import bp as seats_bp
from views.crowd_views import bp as crowd_bp
from views.study_views import bp as study_bp
from views.admin_views import bp as admin_bp

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-me-in-setup")  # 本番では環境変数で決める（docs/setup.md）

for blueprint in [home_bp, login_bp, profile_bp, register_bp, books_bp,
                  reservation_bp, map_bp, wifi_bp, seats_bp, crowd_bp,
                  study_bp, admin_bp]:
    app.register_blueprint(blueprint)

if __name__ == "__main__":
    app.run(debug=True)
```

**画面（`/register`）**
- 担当ファイル：`views/register_views.py`、`templates/register.html`
- 関数：`register`（endpoint `register.register`）
- 氏名、メール、パスワード、パスワード（確認）
- 成功したら `/login?registered=1` へリダイレクト（`url_for("login.login", registered=1)`）
- エラー時は氏名とメールの入力値を残し、パスワードは残さない

**受け入れ条件**
- [ ] 正しく入力すると users.csv に1行増え、password_hash が平文でない
- [ ] 同じメールで2回登録するとエラー（大文字・小文字の違いも同じとみなす）
- [ ] 登録後、ログイン画面に完了メッセージが出る

### books（書籍検索・本のデータ表示）

**books.py の関数**
```python
search_books(keyword)
# 書名・著者・出版社に keyword を含む本の [{"book_id", "title", "author", "shelf", "available"}, ...] を返す

get_book(book_id)
# {"book_id", "title", "author", "publisher", "year", "isbn", "shelf", "available"} か None を返す

add_book(title, author, publisher, year, isbn, shelf)
# 本を1冊追加し、新しい book_id を返す（管理者画面が使う）
```
- 大文字・小文字、前後の空白は区別しない。keyword が空なら空のリスト
- available は CSV では `1`（貸出可）/`0`（貸出中）。関数では True/False で返す

**画面**
- 担当ファイル：`views/books_views.py`、`templates/search.html`、`templates/book.html`
- 関数：`search`（endpoint `books.search`）、`book_detail`（endpoint `books.book_detail`）
- `/search`：検索欄（GET の `?q=`）、結果の表（書名・著者・棚・貸出可/貸出中を色分け）。書名から `url_for("books.book_detail", book_id=...)` へ。0件なら「見つかりませんでした」
- `/books/<book_id>`：本のすべての情報と、棚の場所を館内マップで見るリンク（`url_for("map.floor_map", shelf=棚番号)`）。ない ID なら404

**受け入れ条件**
- [ ] 書名・著者の一部で見つかる。0件のときメッセージが出る
- [ ] 詳細画面にすべての項目が出る

### reservation（予約確認・予約履歴画面・予約取消）
`seats.py`（seats ブランチ）の関数を使って画面を作る。

- 担当ファイル：`views/reservation_views.py`、`templates/reserve.html`、`templates/history.html`
- 関数：`reserve`（endpoint `reservation.reserve`）、`history`（endpoint `reservation.history`）
- `/reserve`（GET）：日付（初期値は今日）・開始・終了時刻を選ぶと、その時間の空席を表示（`seats.get_seats`）。席を選んで「確認へ」
- `/reserve`（POST、確認画面）：席・日付・時間を表示し「この内容で予約する」「戻る」。`/seats` の座席から `?seat_id=` 付きで来たらその席を選んだ状態にする
- 予約する：`seats.reserve_seat` が番号を返したら「予約が完了しました（予約番号 〇）」を出して `url_for("reservation.history")` へ。None なら「その時間は埋まっています」
- `/history`：自分の予約の一覧（`seats.get_user_reservations`）。これからの予約と過去・取消済みを分けて表示
- 取消：これからの予約に「取り消す」ボタン → 「本当に取り消しますか？」の確認 → `seats.cancel_reservation(reservation_id, user_id)`

**受け入れ条件**
- [ ] 確認画面を通らないと予約されない
- [ ] 予約すると履歴に出る。取り消すと「取消済み」になり、その席がまた空く
- [ ] ほかの人の予約は取り消せない

### map（館内マップ）
- 担当ファイル：`views/map_views.py`、`templates/map.html`
- 関数：`floor_map`（endpoint `map.floor_map`）
- `/map`：自習室の座席の配置を、HTMLとCSSのグリッドで図にする（画像は使わない）
- 座席の配置は `seats.SEATS` の area ごとに並べる。今の時間に空いている席は緑、埋まっている席は灰色（`seats.get_seats`）
- 本棚の場所（`shelf`）も図に書き、`?shelf=` で来たらその棚を強調する
- 配置は仮。実際の自習室の配置を確かめたら直す

**受け入れ条件**
- [ ] 空いている席と埋まっている席が色で分かる
- [ ] 本の詳細から来ると、その棚が強調される

### wifi（WIFI設定）

**wifi.py の関数**
```python
get_wifi_info()
# {"name": "ネットワーク名", "steps": ["手順1", "手順2", ...], "notes": ["注意1", ...], "checked": False} を返す
```
- 担当ファイル：`wifi.py`、`views/wifi_views.py`、`templates/wifi.html`
- 関数：`wifi`（endpoint `wifi.wifi`）
- 内容は wifi.py の中に書く。図書館の公式サイトで確かめるまでは各項目を「（確認中）」にし、`checked` を False にする
- `/wifi`：つなぎ方の手順を番号付きで表示。`checked` が False なら「内容は確認中です」と表示

**受け入れ条件**
- [ ] 手順と注意が表示される
- [ ] 確認前は「確認中」と分かる

---

## 7. ③ データベース担当

### data（データベース設計）
- `data/` に4つのCSVを見出し行つきで作り、books.csv には見本の本を15冊ほど入れる（架空の本でよい）
- `docs/database.md` に、下の表とテーブルの関係（user_id・book_id で結びつくこと）を書く
- views ファイルは作らない（画面はなし）

| ファイル | 列 | 説明 |
|---|---|---|
| users.csv | user_id, name, email, password_hash, created_at | 利用者 |
| books.csv | book_id, title, author, publisher, year, isbn, shelf, available | 本。available は 1/0 |
| reservations.csv | reservation_id, user_id, seat_id, date, start, end, status, created_at | 予約。status は `reserved` か `cancelled` |
| study_logs.csv | log_id, user_id, start, end | 学習の記録。end が空なら学習中 |

**受け入れ条件**
- [ ] 4つのCSVが見出し行つきである
- [ ] docs/database.md に列の意味と関係が書いてある

### seats（空席情報）

**seats.py の定数と関数**
```python
SEATS = [{"seat_id": "A-01", "area": "A", "outlet": True}, ...]
# A-01〜A-10（area "A"、コンセントあり）、B-01〜B-10（area "B"、コンセントなし）の20席。仮の配置

OPEN_TIME = "09:00"   # 仮。公式サイトで確かめて直す
CLOSE_TIME = "20:00"  # 仮

get_seats(date, start, end)
# [{"seat_id", "area", "outlet", "reserved": True/False}, ...] を返す。その時間に重なる予約があれば reserved=True

reserve_seat(user_id, seat_id, date, start, end)
# 予約できたら reservation_id を、できなければ None を返す

get_user_reservations(user_id)
# その人の予約を新しい順に [{"reservation_id", "seat_id", "date", "start", "end", "status"}, ...] で返す

get_reservations_by_date(date)
# その日のすべての予約を返す（管理者画面・混雑計算が使う）

cancel_reservation(reservation_id, user_id=None)
# status を cancelled にして True を返す。user_id を渡したときは本人の予約でなければ False。
# user_id が None のときは管理者の取消として誰の予約でも取り消す
```
- 重なりの判定：既存の start < 新しい end かつ 新しい start < 既存の end（`cancelled` は数えない）
- 予約できない条件：開始が終了以降、開館時間の外、存在しない席、同じ人が同じ時間にすでに予約している
- 担当ファイル：`seats.py`、`views/seats_views.py`、`templates/seats.html`
- 関数：`seats_page`（endpoint `seats.seats_page`）
- `/seats`：日付と時間を選ぶと、席を一覧（空き/予約あり、コンセントの有無）で表示。空いている席から `url_for("reservation.reserve", seat_id=席ID)` へ

**受け入れ条件**
- [ ] 重なる時間で同じ席は予約できず、重ならなければできる
- [ ] 取り消した予約は空席に戻る

### crowd（混雑状況確認）

**crowd.py の関数**
```python
get_crowd(date, time)
# その時刻に使われている席の数から {"used": 7, "total": 20, "rate": 0.35, "level": "空いている"} を返す

get_crowd_by_hour(date)
# 開館から閉館まで1時間ごとの [{"time": "09:00", "rate": 0.2, "level": "空いている"}, ...] を返す
```
- level：rate が 0.4 未満なら「空いている」、0.8 未満なら「やや混雑」、それ以上なら「混雑」
- `seats.get_reservations_by_date` と `seats.SEATS` を使う（reservations.csv を直接読まない）
- 担当ファイル：`crowd.py`、`views/crowd_views.py`、`templates/crowd.html`
- 関数：`crowd_page`（endpoint `crowd.crowd_page`）
- `/crowd`：今の混雑（大きく表示）と、今日の1時間ごとの混雑を棒グラフ（HTMLとCSSの横棒）で表示

**受け入れ条件**
- [ ] 予約を増やすと混雑の表示が上がる
- [ ] 3段階が色で分かる

### study（学習時間記録・休憩通知）

**study.py の定数と関数**
```python
BREAK_AFTER_MIN = 50   # 学習を始めてからこの分数で休憩を知らせる
BREAK_LENGTH_MIN = 10  # おすすめの休憩の長さ

start_study(user_id)
# 学習の開始を記録する。すでに学習中なら何もしない

end_study(user_id)
# 学習の終了を記録し、学習した分数を返す。学習中でなければ None

get_active_study(user_id)
# 学習中なら開始日時の文字列、そうでなければ None

get_study_summary(user_id)
# {"today": 分, "week": 分, "logs": [直近10件の {"start", "end", "minutes"}]} を返す
```
- 担当ファイル：`study.py`、`views/study_views.py`、`templates/study.html`、`static/notify.js`
- 関数：`study_page`（endpoint `study.study_page`）。学習の開始・終了は送信専用のサブURL（例：`/study/start`、`/study/end`、POST）を自分の Blueprint に追加してよい
- `/study`：学習中でなければ「学習を始める」、学習中なら開始時刻・経過時間（ページ上で1秒ごとに更新）・「学習を終える」。今日と今週の合計、直近の記録を表示
- 休憩通知：`static/notify.js` で、学習を始めてから `BREAK_AFTER_MIN` 分たったら「〇分勉強しました。{BREAK_LENGTH_MIN}分ほど休憩しませんか？」と知らせる。ブラウザの通知（Notification API）が許可されていればそれを使い、だめなら画面の上にお知らせを出す。その後も `BREAK_AFTER_MIN` 分ごとに知らせる
- 開始日時と分数は、テンプレートから `data-start` と `data-break-after` の属性で notify.js に渡す

**受け入れ条件**
- [ ] 開始・終了で study_logs.csv に記録され、合計時間が増える
- [ ] `BREAK_AFTER_MIN` を 1 にして試すと、1分後に通知が出る
- [ ] ほかのユーザーの記録と混ざらない

---

## 8. ④ システム・管理者担当

### admin（管理者画面）

**admin.py の定数と関数**
```python
is_admin(user)
# 環境変数 ADMIN_EMAILS（カンマ区切り）を読み込み、
# user（session["user"] の辞書）の email が含まれていれば True。未設定や user が None なら False
```
- 担当ファイル：`admin.py`、`views/admin_views.py`、`templates/admin.html`、`tests/test_app.py`
- 関数：`admin_page`（endpoint `admin.admin_page`）
- 実際に許可するメールは環境変数 `ADMIN_EMAILS`（カンマ区切り）から読み込む。未設定なら管理者はいない
- 設定方法は `docs/setup.md` を参照する
- `/admin`：管理者でなければ `url_for("home.home")` へ戻す
- 表示するもの：
  - 利用者の一覧（`users.list_users`）
  - 指定した日の予約一覧（`seats.get_reservations_by_date`）と、各予約の「取り消す」（`seats.cancel_reservation(reservation_id)`、確認つき）
  - 今日の混雑（`crowd.get_crowd_by_hour`）
  - 本の追加フォーム（`books.add_book`）
- 管理者のメールは見本用のものにし、実際の人のメールをGitHubに上げない

**受け入れ条件**
- [ ] 管理者以外は開けない
- [ ] 誰の予約でも取り消せ、取り消すと空席に戻る
- [ ] 本を追加すると検索で見つかる

---

## 9. マージの順番

1. data → register → login（土台。これがないとほかが動かない）
2. seats → crowd → home
3. books → reservation → map → wifi
4. study → profile → admin

- Blueprint にしたので、各ブランチは自分の `views/*_views.py` とテンプレートだけを変えればよく、app.py でのコンフリクトは起きない
- 機能ができたら Pull Request を出し、確認担当が受け入れ条件でチェックしてからマージする
- まだマージされていない機能の関数を使うときは、ガイドの形どおりに呼び出し、動作確認はマージ後に行う

---

## 10. 作業の流れ

```bash
# 作業を始める前に、自分のブランチにいるか確認
git branch

# 自分のブランチで作業してpush
git add 自分のファイル   # git add . は使わない（ほかの人のファイルやCSVの登録データまで入るため）
git commit -m "何をしたか"
git push

# 誰かがマージしたら、自分のブランチに取り込む
git switch main
git pull
git switch 自分のブランチ
git merge main

# 動作確認で書き換わった data/*.csv を元に戻す（data ブランチ以外）
git checkout -- data/
```

## 11. 注意

- パスワードはハッシュ化して保存する（平文でCSVに書かない）
- data/ のCSVは見本データだけ上げ、実際の登録データは上げない（data ブランチ以外は data/*.csv を add しない）
- __pycache__ や venv は .gitignore で上がらないようにしてある。消さない
- コンフリクトを避けるため、自分の `views/<ブランチ名>_views.py` だけを変え、app.py やほかのブランチの views ファイルを変えない。Copilot にファイル全体を整形させない