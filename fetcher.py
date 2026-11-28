import os
import sqlite3
import time

import pandas as pd
from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()
yt = build("youtube", "v3", developerKey=os.getenv("YOUTUBE_API_KEY"))

DB = "cache.db"
units_used = 0  # counts API units spent in this run


def _db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS channels (
        channel_id TEXT PRIMARY KEY, title TEXT, subscribers INTEGER,
        total_views INTEGER, video_count INTEGER, fetched_at REAL)""")
    con.execute("""CREATE TABLE IF NOT EXISTS videos (
        video_id TEXT PRIMARY KEY, channel_id TEXT, title TEXT,
        published_at TEXT, views INTEGER, likes INTEGER,
        comments INTEGER, duration TEXT)""")
    return con


def fetch_video_ids(playlist_id, max_videos):
    global units_used
    ids, token = [], None
    while len(ids) < max_videos:
        r = yt.playlistItems().list(
            part="contentDetails", playlistId=playlist_id,
            maxResults=50, pageToken=token).execute()
        units_used += 1
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        token = r.get("nextPageToken")
        if not token:
            break
    return ids[:max_videos]


def fetch_video_details(channel_id, ids):
    global units_used
    rows = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(
            part="snippet,statistics,contentDetails",
            id=",".join(ids[i:i + 50])).execute()
        units_used += 1
        for v in r["items"]:
            st = v["statistics"]
            rows.append((
                v["id"], channel_id, v["snippet"]["title"],
                v["snippet"]["publishedAt"],
                int(st.get("viewCount", 0)),
                int(st.get("likeCount", 0)),       # missing if likes are hidden
                int(st.get("commentCount", 0)),    # missing if comments are off
                v["contentDetails"]["duration"]))
    return rows


def get_channel_data(channel, max_videos=200, max_age_hours=24):
    cid = channel["id"]
    con = _db()
    row = con.execute(
        "SELECT fetched_at FROM channels WHERE channel_id=?", (cid,)).fetchone()

    if row and time.time() - row[0] < max_age_hours * 3600:
        print("Loaded from cache (0 units)")
    else:
        print("Fetching from YouTube API...")
        playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]
        ids = fetch_video_ids(playlist, max_videos)
        rows = fetch_video_details(cid, ids)
        st = channel["statistics"]
        con.execute("INSERT OR REPLACE INTO channels VALUES (?,?,?,?,?,?)", (
            cid, channel["snippet"]["title"],
            int(st.get("subscriberCount", 0)), int(st.get("viewCount", 0)),
            int(st.get("videoCount", 0)), time.time()))
        con.executemany(
            "INSERT OR REPLACE INTO videos VALUES (?,?,?,?,?,?,?,?)", rows)
        con.commit()

    df = pd.read_sql("SELECT * FROM videos WHERE channel_id=?", con, params=(cid,))
    con.close()
    return df
