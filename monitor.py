#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from config import LINE_OPEN_CHAT_URL, BUZZ_THRESHOLD
from threads_api import get_post_insights, reply_to_post
from sheets_client import get_recent_posts, update_post
from line_works_notify import alert_buzz_detected

COMMENT_TEXT = f"""この投稿に共感してくれてありがとう。

介護のリアルをもっと話せる場を作ってる。

福祉・介護に関わるすべての人に来てほしい👇
「あなたのコミュニティ名」

{LINE_OPEN_CHAT_URL}

一緒に介護業界を変えていこう。"""

def main():
    targets = get_recent_posts(days=2)
    if not targets:
        print("チェック対象の投稿なし")
        return

    for row in targets:
        post_id = str(row["投稿ID"])
        try:
            insights = get_post_insights(post_id)
            likes   = insights.get("likes", 0)
            views   = insights.get("views", 0)
            replies = insights.get("replies", 0)
            print(f"投稿 {post_id}: いいね {likes}件 / 閲覧 {views}回 / 返信 {replies}件")

            update_post(post_id, likes, "posted")

            if likes >= BUZZ_THRESHOLD:
                print(f"バズ検知！（いいね{likes}件）オープンチャットURLをコメントします...")
                reply_to_post(post_id, COMMENT_TEXT)
                update_post(post_id, likes, "commented")
                print("オープンチャットURLコメント完了")
                # LINE WORKS通知
                alert_buzz_detected(post_id, likes, views)
        except Exception as e:
            print(f"エラー: {e}")

if __name__ == "__main__":
    main()
