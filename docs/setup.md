# 管理者設定

管理者として許可するメールアドレスを、環境変数`ADMIN_EMAILS`にカンマ区切りで設定します。メールアドレスは大文字・小文字を区別せずに照合されます。

```bash
export ADMIN_EMAILS="staff@example.test,manager@example.test"
```

未設定または空の場合、管理者はいません。実際の利用者のメールアドレスをソースコードやGitに記録しないでください。
