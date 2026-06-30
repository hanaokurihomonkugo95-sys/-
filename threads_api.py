import requests
import time
from config import ACCESS_TOKEN, USER_ID

BASE_URL = "https://graph.threads.net/v1.0"

def create_post(text):
    res = requests.post(f"{BASE_URL}/{USER_ID}/threads",
        data={"media_type": "TEXT", "text": text, "access_token": ACCESS_TOKEN})
    res.raise_for_status()
    return res.json()["id"]

def publish_post(creation_id):
    time.sleep(3)
    res = requests.post(f"{BASE_URL}/{USER_ID}/threads_publish",
        data={"creation_id": creation_id, "access_token": ACCESS_TOKEN})
    res.raise_for_status()
    return res.json()["id"]

def get_post_insights(post_id):
    """投稿のインサイト（いいね・閲覧・返信）を取得"""
    res = requests.get(f"{BASE_URL}/{post_id}/insights",
        params={"metric": "likes,views,replies", "access_token": ACCESS_TOKEN})
    res.raise_for_status()
    data = res.json().get("data", [])
    result = {"likes": 0, "views": 0, "replies": 0}
    for item in data:
        name = item.get("name")
        values = item.get("values", [{}])
        val = values[0].get("value", 0) if values else 0
        if name in result:
            result[name] = val
    return result

def get_post_likes(post_id):
    """後方互換用：いいね数のみ返す"""
    return get_post_insights(post_id)

def reply_to_post(post_id, text):
    res = requests.post(f"{BASE_URL}/{USER_ID}/threads",
        data={"media_type": "TEXT", "text": text,
              "reply_to_id": post_id, "access_token": ACCESS_TOKEN})
    res.raise_for_status()
    creation_id = res.json()["id"]
    return publish_post(creation_id)
