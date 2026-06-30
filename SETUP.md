# Threads自動投稿システム セットアップガイド

> **このガイドについて**  
> プログラミングの知識がなくても、手順通りに進めれば必ず動きます。  
> 画面の操作に迷ったら、各STEPの「詳しい説明」を読んでください。

---

## 必要なもの（事前準備）

| 必要なもの | 用途 | 費用 |
|---|---|---|
| Threadsアカウント（Metaビジネスアカウント） | 投稿の自動化 | 無料 |
| GitHubアカウント | 自動実行の仕組み | 無料 |
| Googleアカウント | 投稿履歴の記録 | 無料 |
| LINE WORKSアカウント | 通知機能（任意） | 無料プランあり |
| Anthropic APIキー | コンテンツ自動生成 | 従量課金（月数百円程度） |

---

## STEP 1: GitHubアカウントを作成する

GitHubは「プログラムを自動で動かしてくれるサービス」です。無料で使えます。

### 手順

1. **https://github.com** をブラウザで開く
2. 右上の「Sign up」をクリック
3. メールアドレス、パスワード、ユーザー名を入力して登録
4. メールに届いた確認コードを入力して完了

### ポイント
- ユーザー名は後から変えにくいので、シンプルなものを選んでください
- メールアドレスは普段使うものを登録してください

---

## STEP 2: このリポジトリ（ファイル一式）をGitHubにコピーする

「リポジトリ」とは、GitHubでファイルをまとめて管理する場所のことです。

### 手順

1. GitHubにログインした状態で、このシステムのリポジトリページを開く
2. 右上の「Fork」ボタンをクリック
3. 「Create fork」をクリック
4. 自分のGitHubアカウントにコピーが作成される

**または、新規リポジトリとして作成する場合：**

1. GitHubの右上「＋」→「New repository」をクリック
2. リポジトリ名を入力（例：`threads-auto-post`）
3. 「Private」を選択（他の人に見られないように）
4. 「Create repository」をクリック
5. このシステムのファイルをすべてアップロード

---

## STEP 3: Threads APIトークンを取得する

APIトークンとは「Threadsに自動投稿する許可証」のようなものです。

### 3-1: Metaビジネスアカウントを用意する

1. **https://business.facebook.com** を開く
2. Facebookアカウントでログイン
3. 左メニューから「設定」→「ビジネス設定」を開く
4. Threadsアカウントと連携していることを確認

### 3-2: Meta for Developersでアプリを作成する

1. **https://developers.facebook.com** を開く
2. 右上の「マイアプリ」→「アプリを作成」をクリック
3. 「ビジネス」を選択して次へ
4. アプリ名を入力（例：「Threads自動投稿」）して作成

### 3-3: Threads APIを有効にする

1. 作成したアプリのダッシュボードを開く
2. 左メニュー「製品を追加」からThreads APIを探して「設定」
3. 「Threads APIに移動」をクリック
4. 「テストユーザーを追加」で自分のアカウントを追加

### 3-4: アクセストークンを取得する

1. 左メニュー「ツール」→「グラフAPIエクスプローラー」を開く
2. 右上のアプリ選択で自分のアプリを選択
3. 「アクセストークンを生成」をクリック
4. 以下の権限にチェックを入れる：
   - `threads_basic`
   - `threads_content_publish`
   - `threads_manage_insights`
   - `threads_read_replies`
5. 「アクセストークンを生成」ボタンを押す
6. 表示された長い文字列が**アクセストークン**です（メモしておく）

### 3-5: ユーザーIDを確認する

1. グラフAPIエクスプローラーで以下を入力してEnter：
   ```
   me?fields=id,name
   ```
2. 表示された `"id"` の値が**ThreadsユーザーID**です（メモしておく）

> ⚠️ **重要**：アクセストークンは有効期限（60日）があります。  
> 定期的に更新が必要です。更新方法は「よくある質問」を参照。

---

## STEP 4: Googleスプレッドシートを準備する

投稿履歴や分析データを記録するためのスプレッドシートを用意します。

### 4-1: スプレッドシートを作成する

1. **https://sheets.google.com** を開く
2. 「新しいスプレッドシートを作成」をクリック
3. タイトルを「Threads投稿記録」などに変更
4. URLの中に含まれる長い文字列が**スプレッドシートID**です

   例：`https://docs.google.com/spreadsheets/d/`**ここがID**`/edit`

### 4-2: シートのタブ名を変更する

1. 画面下部のタブ「シート1」を右クリック
2. 「名前を変更」→「投稿記録」と入力

### 4-3: Googleサービスアカウントを作成する

サービスアカウントとは「プログラムがGoogleにアクセスするための専用アカウント」です。

1. **https://console.cloud.google.com** を開く
2. 上部の「プロジェクトを選択」→「新しいプロジェクト」を作成
3. プロジェクト名を入力（例：「threads-auto」）して作成
4. 左メニュー「APIとサービス」→「ライブラリ」を開く
5. 「Google Sheets API」を検索して「有効にする」
6. 左メニュー「IAMと管理」→「サービスアカウント」を開く
7. 「サービスアカウントを作成」をクリック
8. 名前を入力（例：「threads-bot」）して作成
9. 作成したサービスアカウントをクリック
10. 「キー」タブ→「鍵を追加」→「新しい鍵を作成」
11. 「JSON」を選択して「作成」→ファイルが自動ダウンロードされる
12. ダウンロードされたJSONファイルの中身をテキストエディタで開く

### 4-4: スプレッドシートにアクセス権を付与する

1. ダウンロードしたJSONファイルの中の `"client_email"` の値をコピー
   （`something@project.iam.gserviceaccount.com` という形式）
2. スプレッドシートを開き、右上「共有」ボタンをクリック
3. コピーしたメールアドレスを入力して「編集者」権限で追加

---

## STEP 5: GitHub Secretsに設定する

「Secrets（シークレット）」とは、パスワードなどの重要な情報を安全に保存する場所です。

### 手順

1. GitHubの自分のリポジトリを開く
2. 上部タブ「Settings（設定）」をクリック
3. 左メニュー「Secrets and variables」→「Actions」をクリック
4. 「New repository secret」ボタンをクリック
5. 以下の項目を1つずつ追加する

### 設定項目一覧

| 項目名（Name） | 設定する値（Value） | 取得場所 |
|---|---|---|
| `ACCESS_TOKEN` | ThreadsのアクセストークンSTEP 3-4で取得） | Meta Developers |
| `USER_ID` | ThreadsのユーザーID（STEP 3-5で取得） | Meta Developers |
| `LINE_OPEN_CHAT_URL` | あなたのLINEオープンチャットのURL | LINEオープンチャット |
| `SPREADSHEET_ID` | スプレッドシートのID（STEP 4-1で確認） | Googleスプレッドシート |
| `SERVICE_ACCOUNT_JSON` | サービスアカウントJSONファイルの中身すべて | STEP 4-3でダウンロード |
| `ANTHROPIC_API_KEY` | AnthropicのAPIキー | https://console.anthropic.com |
| `BUZZ_THRESHOLD` | バズ判定のいいね数（例：`10`） | 任意（デフォルト10） |

**LINE WORKS通知を使う場合は追加で設定：**

| 項目名（Name） | 設定する値（Value） |
|---|---|
| `LW_CLIENT_ID` | LINE WORKS Developer ConsoleのClient ID |
| `LW_CLIENT_SECRET` | LINE WORKS Developer ConsoleのClient Secret |
| `LW_SERVICE_ACCOUNT` | サービスアカウントのメールアドレス |
| `LW_BOT_ID` | BotのID |
| `LW_PRIVATE_KEY` | 秘密鍵ファイルの中身 |
| `LW_OWNER_USER_ID` | 通知を受け取るユーザーのUUID |
| `LW_THREADS_CHANNEL_ID` | Threads通知グループのチャンネルID |
| `LW_STAFF_CHANNEL_ID` | スタッフ管理グループのチャンネルID |

### SERVICE_ACCOUNT_JSONの設定方法

1. STEP 4-3でダウンロードしたJSONファイルをテキストエディタ（メモ帳など）で開く
2. 中身をすべて選択してコピー（Ctrl+A → Ctrl+C）
3. GitHubのSecretsの `SERVICE_ACCOUNT_JSON` の値にそのまま貼り付け

---

## STEP 6: 動作確認

設定が完了したら、実際に動くか確認します。

### 手動テスト実行

1. GitHubのリポジトリ上部「Actions」タブをクリック
2. 左メニュー「Daily Post」をクリック
3. 右側「Run workflow」ボタンをクリック
4. 「Run workflow」を押す
5. 緑のチェックマークが出れば成功！
6. Threadsアプリを開いて投稿されているか確認

### 確認ポイント

- Threadsに投稿が表示されているか？
- Googleスプレッドシートの「投稿記録」シートに記録が追加されているか？
- LINE WORKSに通知が届いているか？（設定した場合）

### 失敗した場合

1. 「Actions」タブで赤い「✗」をクリック
2. エラーメッセージを確認
3. 「よくある質問・トラブルシューティング」を参照

---

## よくある質問・トラブルシューティング

### Q: アクセストークンの有効期限が切れました

Threadsのアクセストークンは60日で期限切れになります。

**更新方法：**
1. STEP 3-4の手順で新しいトークンを取得
2. GitHubのSecretsで `ACCESS_TOKEN` の値を新しいものに更新

定期的な更新を忘れないよう、カレンダーにリマインダーを設定しておくことをお勧めします。

---

### Q: 「Actions」タブが見当たらない

リポジトリの設定でActionsが有効になっていない可能性があります。

1. リポジトリの「Settings」→「Actions」→「General」を開く
2. 「Allow all actions and reusable workflows」を選択
3. 「Save」をクリック

---

### Q: Googleスプレッドシートに記録されない

サービスアカウントのアクセス権が正しく設定されているか確認してください。

1. スプレッドシートを開く
2. 右上「共有」をクリック
3. `something@project.iam.gserviceaccount.com` が「編集者」として追加されているか確認
4. されていない場合はSTEP 4-4を再実行

---

### Q: LINE WORKS通知が届かない

1. `LW_CLIENT_ID` など各Secretの値に余分なスペースや改行が入っていないか確認
2. LINE WORKSのBotがグループに追加されているか確認
3. チャンネルIDが正しいか確認（LINE WORKS Developer Consoleで確認可能）

---

### Q: 投稿が重複する

Watchdog機能が補填投稿を行い、重複が発生することがあります。

1. Googleスプレッドシートの「投稿記録」シートを開く
2. 重複した投稿の行のステータスを確認
3. 必要に応じて手動で削除

---

### Q: 投稿内容を変更したい

`posts_bank.py` ファイルを編集してください。

1. GitHubのリポジトリで `posts_bank.py` を開く
2. 右上の鉛筆アイコン（Edit）をクリック
3. `hook`（メイン投稿文）と `detail`（コメント文）を編集
4. 「Commit changes」ボタンで保存

---

### Q: 週1回のコンテンツ自動生成を使いたい

`weekly_improve.py` が毎週日曜日に自動実行され、新しい投稿を28本生成します。

- Anthropic APIキーが `ANTHROPIC_API_KEY` に設定されていることを確認
- `weekly_improve.py` の `BRAND_GUIDELINES` をあなたのアカウントのコンセプトに合わせて書き換えてください

---

### Q: 1日の投稿本数を変えたい

`daily_post.yml` のcronスケジュールを変更してください。

例：1日3本に減らす場合
```yaml
- cron: '0 22 * * *'   # JST 7:00
- cron: '0 2 * * *'    # JST 11:00
- cron: '0 12 * * *'   # JST 21:00
```

同時に `watchdog.py` の `TARGET_TIMES` リストも投稿時刻に合わせて変更してください。

---

## サポート

セットアップで困ったことがあれば、このシステムを提供してくれた方にご相談ください。

エラーメッセージが出た場合は、そのメッセージをそのままコピーして共有いただけると、
問題の特定がスムーズになります。
