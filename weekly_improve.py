#!/usr/bin/env python3
"""
週次改善サイクル
① スプレッドシートから過去7日の実績を取得
② 高パフォーマンス投稿を分析（Claude API）
③ 改善ポイントを抽出してレポート保存
④ 新コンテンツを生成してposts_bank.pyに追加
"""
import os, sys, json, re
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
sys.path.insert(0, os.path.dirname(__file__))

import anthropic
import gspread
from google.oauth2.service_account import Credentials
from config import ANTHROPIC_API_KEY, SPREADSHEET_ID, SERVICE_ACCOUNT_FILE

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# ブランドガイドラインをあなたの運用方針に合わせて書き換えてください
BRAND_GUIDELINES = """
【ブランドガイドライン】
立ち位置：あなたのアカウントのコンセプトをここに記述してください
トーン：断定しない・業界批判しない・伴走者として・芯はある
種別比率：共感型35%・問いかけ型30%・ストーリー型25%・業界提言型10%
構成：フック（100字以内）＋詳細コメント（具体的観察・問いかけで締める）
"""

def get_gc():
    sa_json = os.environ.get("SERVICE_ACCOUNT_JSON")
    if sa_json:
        creds = Credentials.from_service_account_info(json.loads(sa_json), scopes=SCOPES)
    else:
        creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return gspread.authorize(creds)

def get_weekly_data():
    gc = get_gc()
    sheet = gc.open_by_key(SPREADSHEET_ID).sheet1
    records = sheet.get_all_records()
    cutoff = datetime.now(JST) - timedelta(days=7)
    weekly = []
    for r in records:
        try:
            dt = datetime.strptime(r["日付"], "%Y-%m-%d %H:%M")
            if dt >= cutoff:
                weekly.append(r)
        except:
            pass
    return weekly

def analyze_performance(records):
    """週次パフォーマンスをClaudeで分析"""
    if not records:
        return "今週の投稿データなし", {}

    total = len(records)
    total_likes = sum(int(r.get("いいね数", 0)) for r in records)
    avg_likes = total_likes / total if total > 0 else 0
    buzzed = [r for r in records if r.get("ステータス") == "commented"]
    top_posts = sorted(records, key=lambda x: int(x.get("いいね数", 0)), reverse=True)[:5]

    stats = {
        "投稿数": total,
        "総いいね": total_likes,
        "平均いいね": round(avg_likes, 1),
        "バズ数": len(buzzed),
    }

    top_text = "\n".join([
        f"【いいね{r.get('いいね数',0)}】{r.get('投稿内容',r.get('text',''))}"
        for r in top_posts
    ])

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": f"""{BRAND_GUIDELINES}

今週の投稿実績：
- 投稿数：{total}本
- 平均いいね：{avg_likes:.1f}件
- バズ投稿：{len(buzzed)}本

【トップ5投稿】
{top_text}

以下を分析してください：
1. 今週の成果サマリー（2〜3行）
2. 伸びた投稿の共通パターン
3. 改善すべき点（具体的に）
4. 来週力を入れるべきコンテンツの方向性"""
        }]
    )
    return message.content[0].text, stats

def generate_weekly_posts(analysis, count=28):
    """分析を踏まえた新コンテンツ生成"""
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=8000,
        messages=[{
            "role": "user",
            "content": f"""{BRAND_GUIDELINES}

【今週の分析結果】
{analysis}

上記を踏まえ、来週分の投稿を{count}本生成してください。
種別比率を守り、分析で出た改善ポイントを反映すること。

出力形式（JSONのみ）：
[
  {{
    "type": "共感型|問いかけ型|ストーリー型|業界提言型",
    "hook": "フック文（100字以内）",
    "detail": "詳細コメント文"
  }},
  ...
]"""
        }]
    )
    text = message.content[0].text
    match = re.search(r'\[.*\]', text, re.DOTALL)
    if not match:
        return []
    try:
        return json.loads(match.group(0))
    except:
        return []

def append_to_posts_bank(new_posts):
    bank_file = os.path.join(os.path.dirname(__file__), "posts_bank.py")
    with open(bank_file, "r", encoding="utf-8") as f:
        content = f.read()

    additions = ""
    for post in new_posts:
        hook = post.get("hook", "").replace('"""', '\\"\\"\\"')
        detail = post.get("detail", "").replace('"""', '\\"\\"\\"')
        post_type = post.get("type", "共感型")
        additions += f'\n    {{\n        "type": "{post_type}",\n        "hook": """{hook}""",\n        "detail": """{detail}""",\n    }},\n'

    updated = re.sub(r'\]\s*$', additions + ']', content, flags=re.DOTALL)
    with open(bank_file, "w", encoding="utf-8") as f:
        f.write(updated)
    return len(new_posts)

def save_report(analysis, stats):
    """分析レポートをスプレッドシートに保存"""
    try:
        gc = get_gc()
        spreadsheet = gc.open_by_key(SPREADSHEET_ID)
        try:
            sheet = spreadsheet.worksheet("週次改善レポート")
        except gspread.WorksheetNotFound:
            sheet = spreadsheet.add_worksheet(title="週次改善レポート", rows=500, cols=5)
            sheet.append_row(["日付", "投稿数", "平均いいね", "バズ数", "分析・改善ポイント"])

        sheet.append_row([
            datetime.now(JST).strftime("%Y-%m-%d"),
            stats.get("投稿数", 0),
            stats.get("平均いいね", 0),
            stats.get("バズ数", 0),
            analysis[:3000]
        ])
        print("週次レポートをスプレッドシートに保存しました")
    except Exception as e:
        print(f"レポート保存エラー: {e}")

def main():
    print("=== 週次改善サイクル開始 ===")
    print(f"実行日時: {datetime.now(JST).strftime('%Y-%m-%d %H:%M')}")

    print("\n① 今週の実績データ取得中...")
    records = get_weekly_data()
    print(f"   {len(records)}件の投稿を取得")

    print("\n② パフォーマンス分析中（Claude API）...")
    analysis, stats = analyze_performance(records)
    print("分析完了:")
    print(analysis[:500] + "...")

    save_report(analysis, stats)

    print("\n③ 来週分コンテンツ28本生成中...")
    new_posts = generate_weekly_posts(analysis, count=28)
    if new_posts:
        count = append_to_posts_bank(new_posts)
        print(f"{count}本をposts_bank.pyに追加")
    else:
        print("コンテンツ生成失敗")

    print("\n=== 週次改善サイクル完了 ===")
    print(f"投稿数: {stats.get('投稿数',0)}本 | 平均いいね: {stats.get('平均いいね',0)} | バズ: {stats.get('バズ数',0)}本")

if __name__ == "__main__":
    main()
