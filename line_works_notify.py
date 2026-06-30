#!/usr/bin/env python3
"""
LINE WORKS Bot 通知モジュール
- Threads関連通知 → 「Threads通知」グループへ
- スタッフ管理通知 → 「スタッフ管理アラート」グループへ
- 管理者へのDM → 重要な個人通知のみ
"""
import os
import time
import requests

try:
    import jwt
except ImportError:
    jwt = None

# ========== LINE WORKS 認証情報 ==========
# LINE WORKS Developer Console で確認できます
CLIENT_ID     = os.environ.get("LW_CLIENT_ID",     "あなたのLINE WORKSクライアントID")
CLIENT_SECRET = os.environ.get("LW_CLIENT_SECRET",  "あなたのLINE WORKSクライアントシークレット")
SERVICE_ACCOUNT = os.environ.get("LW_SERVICE_ACCOUNT", "あなたのサービスアカウント@ドメイン名")
BOT_ID        = os.environ.get("LW_BOT_ID",         "あなたのBotID")

# 秘密鍵（ファイルパスまたは環境変数に直接設定）
PRIVATE_KEY_FILE = os.environ.get("LW_PRIVATE_KEY_FILE", "private_key.key")
PRIVATE_KEY_CONTENT = os.environ.get("LW_PRIVATE_KEY", "")

# ========== 通知対象ユーザー ==========
# userId は LINE WORKS API の UUID 形式（管理者コンソールで確認）
OWNER_USER_ID = os.environ.get("LW_OWNER_USER_ID", "あなたのLINE WORKSユーザーID（UUID形式）")

# リーダー・幹部のuserIdを追加（カンマ区切りで複数指定可能）
LEADER_USER_IDS = [uid.strip() for uid in
                   os.environ.get("LW_LEADER_USER_IDS", "").split(",")
                   if uid.strip()]

# 全通知対象（管理者 + リーダー全員）
ALL_NOTIFY_IDS = list(dict.fromkeys([OWNER_USER_ID] + LEADER_USER_IDS))

# ========== グループチャンネルID ==========
# Bot API v2.0: /v1.0/bots/{botId}/channels/{channelId}/messages
THREADS_CHANNEL_ID = os.environ.get(
    "LW_THREADS_CHANNEL_ID", "あなたのThreads通知グループのチャンネルID"
)  # 「Threads通知」グループ

STAFF_CHANNEL_ID = os.environ.get(
    "LW_STAFF_CHANNEL_ID", "あなたのスタッフ管理アラートグループのチャンネルID"
)  # 「スタッフ管理アラート」グループ


def _get_private_key():
    """秘密鍵を取得（環境変数優先、なければファイルから）"""
    if PRIVATE_KEY_CONTENT:
        return PRIVATE_KEY_CONTENT.replace("\\n", "\n")
    if os.path.exists(PRIVATE_KEY_FILE):
        with open(PRIVATE_KEY_FILE) as f:
            return f.read()
    raise FileNotFoundError(f"LINE WORKS 秘密鍵が見つかりません: {PRIVATE_KEY_FILE}")


def _get_access_token():
    """JWT認証でアクセストークンを取得"""
    if jwt is None:
        raise ImportError("PyJWT がインストールされていません: pip install PyJWT")

    private_key = _get_private_key()
    now = int(time.time())
    payload = {
        "iss": CLIENT_ID,
        "sub": SERVICE_ACCOUNT,
        "iat": now,
        "exp": now + 3600,
    }
    jwt_token = jwt.encode(payload, private_key, algorithm="RS256")

    res = requests.post(
        "https://auth.worksmobile.com/oauth2/v2.0/token",
        data={
            "assertion": jwt_token,
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "scope": "bot",
        },
        timeout=10,
    )
    res.raise_for_status()
    return res.json()["access_token"]


def _send_dm(access_token, user_id, message_text):
    """指定ユーザーにDMを送信"""
    url = f"https://www.worksapis.com/v1.0/bots/{BOT_ID}/users/{user_id}/messages"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    body = {
        "content": {
            "type": "text",
            "text": message_text,
        }
    }
    res = requests.post(url, headers=headers, json=body, timeout=10)
    return res.status_code, res.text


def _send_channel_message(access_token, channel_id, message_text):
    """グループチャンネルにメッセージを送信"""
    url = f"https://www.worksapis.com/v1.0/bots/{BOT_ID}/channels/{channel_id}/messages"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    body = {
        "content": {
            "type": "text",
            "text": message_text,
        }
    }
    res = requests.post(url, headers=headers, json=body, timeout=10)
    return res.status_code, res.text


def notify_owner(message):
    """管理者にDMで通知（個人向け重要連絡）"""
    try:
        token = _get_access_token()
        code, resp = _send_dm(token, OWNER_USER_ID, message)
        if code in (200, 201):
            print(f"[LINE WORKS] 管理者にDM送信OK")
        else:
            print(f"[LINE WORKS] DM送信失敗: {code} {resp}")
    except Exception as e:
        print(f"[LINE WORKS] エラー: {e}")


def notify_threads_group(message):
    """「Threads通知」グループに投稿"""
    try:
        token = _get_access_token()
        code, resp = _send_channel_message(token, THREADS_CHANNEL_ID, message)
        if code in (200, 201):
            print(f"[LINE WORKS] Threads通知グループ送信OK")
        else:
            print(f"[LINE WORKS] Threads通知グループ送信失敗: {code} {resp}")
    except Exception as e:
        print(f"[LINE WORKS] エラー: {e}")


def notify_staff_group(message):
    """「スタッフ管理アラート」グループに投稿"""
    try:
        token = _get_access_token()
        code, resp = _send_channel_message(token, STAFF_CHANNEL_ID, message)
        if code in (200, 201):
            print(f"[LINE WORKS] スタッフ管理アラートグループ送信OK")
        else:
            print(f"[LINE WORKS] スタッフ管理アラートグループ送信失敗: {code} {resp}")
    except Exception as e:
        print(f"[LINE WORKS] エラー: {e}")


def notify_all(message):
    """管理者 + リーダー全員にDM通知（後方互換用）"""
    try:
        token = _get_access_token()
        for user_id in ALL_NOTIFY_IDS:
            try:
                code, resp = _send_dm(token, user_id, message)
                status = "OK" if code in (200, 201) else f"失敗({code})"
                print(f"[LINE WORKS] {user_id[:8]}... → {status}")
            except Exception as e:
                print(f"[LINE WORKS] {user_id[:8]}... 送信エラー: {e}")
    except Exception as e:
        print(f"[LINE WORKS] トークン取得エラー: {e}")


# ========== 用途別 通知ショートカット ==========

def alert_threads_failure(post_num, error_msg):
    """Threads投稿失敗アラート → Threads通知グループへ"""
    msg = (
        f"【Threads投稿失敗】\n"
        f"投稿番号: #{post_num}\n"
        f"エラー: {error_msg}\n\n"
        f"GitHub Actions ログを確認してください。\n"
        f"https://github.com/あなたのGitHubユーザー名/あなたのリポジトリ名/actions"
    )
    notify_threads_group(msg)


def alert_threads_success(post_num, hook_text):
    """Threads投稿成功通知 → Threads通知グループへ"""
    short_hook = hook_text[:40] + "..." if len(hook_text) > 40 else hook_text
    msg = (
        f"【Threads投稿完了】\n"
        f"投稿#{post_num}: {short_hook}"
    )
    notify_threads_group(msg)


def alert_buzz_detected(post_id, likes, views):
    """バズ検知通知 → Threads通知グループへ"""
    msg = (
        f"【バズ検知！】\n"
        f"投稿ID: {post_id}\n"
        f"いいね: {likes}件 / 閲覧: {views}回\n\n"
        f"オープンチャットURLを自動コメントしました。"
    )
    notify_threads_group(msg)


def alert_high_risk_staff(staff_list):
    """リスク高スタッフアラート → スタッフ管理アラートグループへ"""
    if not staff_list:
        return
    lines = "\n".join([f"・{s['name']}（{s['layer']}）リスク: {s['risk']}" for s in staff_list])
    msg = (
        f"【スタッフリスクアラート】\n"
        f"以下のスタッフが高リスク判定です：\n\n"
        f"{lines}\n\n"
        f"早急に面談を検討してください。"
    )
    notify_staff_group(msg)


def alert_interview_due(staff_list):
    """面談期限アラート → スタッフ管理アラートグループへ"""
    if not staff_list:
        return
    lines = "\n".join([f"・{s['name']}（{s['layer']}）次回面談: {s['due']}" for s in staff_list])
    msg = (
        f"【面談期限アラート】\n"
        f"以下のスタッフの面談期限が迫っています：\n\n"
        f"{lines}"
    )
    notify_staff_group(msg)


if __name__ == "__main__":
    import sys
    # テスト送信
    target = sys.argv[1] if len(sys.argv) > 1 else "both"

    if target in ("threads", "both"):
        print("Threads通知グループにテスト送信...")
        notify_threads_group("【テスト】Threads通知グループの動作確認です！投稿失敗・バズ検知はここに届きます。")

    if target in ("staff", "both"):
        print("スタッフ管理アラートグループにテスト送信...")
        notify_staff_group("【テスト】スタッフ管理アラートグループの動作確認です！リスクアラート・面談期限通知はここに届きます。")

    if target == "dm":
        print("管理者にDMテスト送信...")
        notify_owner("【テスト】DMテストです。")

    print("完了")
