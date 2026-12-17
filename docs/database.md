# データベース設計（CSV）

データは `data/` フォルダの4つのCSVに保存する。すべて1行目が見出し行（UTF-8）。
本は架空のサンプルである。

## テーブル一覧

| ファイル | 列 | 説明 |
|---|---|---|
| users.csv | user_id, name, email, password_hash, created_at | 利用者 |
| books.csv | book_id, title, author, publisher, year, isbn, shelf, available | 本。available は 1（貸出可）/ 0（貸出中） |
| reservations.csv | reservation_id, user_id, seat_id, date, start, end, status, created_at | 席の予約。status は reserved か cancelled |
| study_logs.csv | log_id, user_id, start, end | 学習の記録。end が空なら学習中 |

## 列の意味

- **user_id / book_id / reservation_id / log_id**：各テーブルの通し番号（主キー）。
- **password_hash**：パスワードそのものではなく、ハッシュ化した文字列を入れる。
- **seat_id**：座席の番号。`A-01`〜`A-10`、`B-01`〜`B-10` の20席（seats.py の SEATS）。座席は CSV ではなく seats.py に持つ。
- **date**：`YYYY-MM-DD`。**start / end**（予約）：`HH:MM`。
- **created_at**：作成日時 `YYYY-MM-DD HH:MM:SS`。
- **study_logs の start / end**：`YYYY-MM-DD HH:MM:SS`。end が空なら学習中。
- **shelf**：本棚の場所。

## テーブルの関係

- `reservations.user_id` → `users.user_id`（誰の予約か）
- `study_logs.user_id` → `users.user_id`（誰の学習記録か）
- `reservations.seat_id` → seats.py の SEATS の `seat_id`
- 1人の利用者は、複数の予約と複数の学習記録を持てる（1対多）。
- books.csv は今回、ほかのテーブルと結びつけていない（`book_id` で結びつける拡張は今後の課題）。

```
users (user_id) ──< reservations (user_id, seat_id)
users (user_id) ──< study_logs   (user_id)
books (book_id)   （単独）
```

## 予約の重なりの判定

同じ日の既存の予約（cancelled は数えない）について、
`既存の start < 新しい end` かつ `新しい start < 既存の end` なら重なる。
