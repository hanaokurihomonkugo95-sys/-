#!/usr/bin/env python3
import os
import sys
import json
sys.path.insert(0, os.path.dirname(__file__))

import gspread
from google.oauth2.service_account import Credentials
from config import SPREADSHEET_ID, SERVICE_ACCOUNT_FILE

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
HEADERS = ["日付", "投稿ID", "番号", "投稿内容", "いいね数", "ステータス"]

def get_sheet():
    # GitHub Actions では環境変数からJSONを復元
    sa_json = os.environ.get("SERVICE_ACCOUNT_JSON")
    if sa_json:
        info = json.loads(sa_json)
        creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    else:
        creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    gc = gspread.authorize(creds)
    sheet = gc.open_by_key(SPREADSHEET_ID).worksheet("投稿記録")
    if not sheet.row_values(1):
        sheet.append_row(HEADERS)
    return sheet

def get_next_index():
    sheet = get_sheet()
    records = sheet.get_all_records()
    posted = [r for r in records if r.get("ステータス") in ("posted", "commented")]
    return len(posted)

def append_post(row: dict):
    sheet = get_sheet()
    sheet.append_row([
        row["date"], row["post_id"], row["index"],
        row["text"], row["likes"], row["status"]
    ])

def update_post(post_id: str, likes: int, status: str):
    sheet = get_sheet()
    records = sheet.get_all_records()
    for i, rec in enumerate(records, start=2):
        if str(rec.get("投稿ID")) == str(post_id):
            sheet.update_cell(i, 5, likes)
            sheet.update_cell(i, 6, status)
            return

def get_recent_posts(days=2):
    from datetime import datetime, timedelta
    sheet = get_sheet()
    records = sheet.get_all_records()
    cutoff = datetime.now() - timedelta(days=days)
    result = []
    for r in records:
        try:
            dt = datetime.strptime(r["日付"], "%Y-%m-%d %H:%M")
            if dt >= cutoff and r.get("ステータス") == "posted":
                result.append(r)
        except Exception:
            pass
    return result
