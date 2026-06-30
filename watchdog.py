#!/usr/bin/env python3
"""
Watchdog: 今日の投稿数をチェックし、不足していたら補填投稿する
毎日JST17:00に実行。今日10本投稿されているべきところ、
不足分だけdaily_post.pyを追加実行する。
"""
import os, sys, requests
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.dirname(__file__))

from sheets_client import get_next_index
from posts_bank import POSTS

# JST
JST = timezone(timedelta(hours=9))
now_jst = datetime.now(JST)
today_str = now_jst.strftime("%Y-%m-%d")

# 今日の投稿ターゲット時刻（JST）
TARGET_TIMES = [1, 7, 9, 11, 13, 15, 17, 19, 21, 23]

def count_today_posts():
    """スプレッドシートから今日の投稿数を確認"""
    try:
        import gspread
        from google.oauth2.service_account import Credentials
        import json

        SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
        SPREADSHEET_ID = os.environ.get("SPREADSHEET_ID", "")
        sa_json = os.environ.get("SERVICE_ACCOUNT_JSON")

        if sa_json:
            creds = Credentials.from_service_account_info(json.loads(sa_json), scopes=SCOPES)
        else:
            from config import SERVICE_ACCOUNT_FILE
            creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

        gc = gspread.authorize(creds)
        sheet = gc.open_by_key(SPREADSHEET_ID).sheet1
        records = sheet.get_all_records()

        today_posts = [r for r in records if str(r.get("日付", "")).startswith(today_str)]
        return len(today_posts)
    except Exception as e:
        print(f"シート確認エラー: {e}")
        return -1

def should_have_posted_by_now():
    """現在時刻までに投稿されているべき本数"""
    current_hour = now_jst.hour
    return sum(1 for t in TARGET_TIMES if t <= current_hour)

def main():
    current_hour = now_jst.hour
    expected = should_have_posted_by_now()
    actual = count_today_posts()

    print(f"[Watchdog] {today_str} JST {current_hour}時時点")
    print(f"  想定投稿数: {expected}本 / 実際の投稿数: {actual}本")

    if actual < 0:
        print("  シート確認失敗。スキップします。")
        return

    missing = expected - actual
    if missing <= 0:
        print(f"  投稿数は正常です。補填不要。")
        return

    print(f"  {missing}本不足！補填します...")

    # 補填投稿
    import daily_post
    for i in range(missing):
        print(f"  補填 {i+1}/{missing}...")
        try:
            daily_post.main()
        except Exception as e:
            print(f"  補填失敗: {e}")
            break

    # LINE WORKSで管理者に報告
    try:
        from line_works_notify import notify_owner
        notify_owner(
            f"【Watchdog補填完了】\n"
            f"{today_str}\n"
            f"不足: {missing}本 → 補填投稿しました。\n"
            f"想定: {expected}本 / 実績: {actual}本"
        )
    except Exception as e:
        print(f"  LINE WORKS通知失敗: {e}")

if __name__ == "__main__":
    main()
