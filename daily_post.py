#!/usr/bin/env python3
"""
日次自動投稿スクリプト
フック（メイン投稿）→ 詳細（コメント）の2段階投稿
"""
import os, sys, time
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.dirname(__file__))

from threads_api import create_post, publish_post, reply_to_post
from posts_bank import POSTS
from sheets_client import get_next_index, append_post
from line_works_notify import alert_threads_failure

def main():
    index = get_next_index()
    if index >= len(POSTS):
        print("全投稿完了。新しいコンテンツが必要です。")
        try:
            from line_works_notify import notify_owner
            notify_owner("⚠️【Threads】全投稿が完了しました。新しいコンテンツの追加が必要です。")
        except Exception:
            pass
        return

    post = POSTS[index]

    # 新形式（dict）か旧形式（str）かを判定
    if isinstance(post, dict):
        hook = post.get("hook", "")
        detail = post.get("detail", "")
        post_type = post.get("type", "共感型")
    else:
        hook = post
        detail = ""
        post_type = "不明"

    print(f"投稿中... ({index+1}/{len(POSTS)}) [{post_type}]")
    print(f"フック: {hook[:40]}...")

    try:
        # ① メイン投稿（フック）
        creation_id = create_post(hook)
        post_id = publish_post(creation_id)
        print(f"メイン投稿完了: {post_id}")
    except Exception as e:
        print(f"投稿失敗: {e}")
        alert_threads_failure(index + 1, str(e))
        raise

    # ② 詳細コメント（3秒待ってから返信）
    detail_id = ""
    if detail:
        time.sleep(3)
        try:
            detail_id = reply_to_post(post_id, detail)
            print(f"詳細コメント完了: {detail_id}")
        except Exception as e:
            print(f"詳細コメント失敗（メイン投稿は成功）: {e}")

    # スプレッドシートに記録
    row = {
        "date": datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M"),
        "post_id": post_id,
        "index": index,
        "text": hook[:50].replace("\n", " ") + "...",
        "likes": 0,
        "status": "posted"
    }
    append_post(row)
    print(f"投稿完了 [{post_type}] index={index}")

if __name__ == "__main__":
    main()
