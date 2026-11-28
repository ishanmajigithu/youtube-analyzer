import os
import re
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()
yt = build("youtube", "v3", developerKey=os.getenv("YOUTUBE_API_KEY"))


def _channel_by(**kw):
    r = yt.channels().list(part="id,snippet,statistics,contentDetails,brandingSettings", **kw).execute()
    return r["items"][0] if r.get("items") else None


def _from_video(video_id):
    r = yt.videos().list(part="snippet", id=video_id).execute()
    if not r.get("items"):
        return None
    return _channel_by(id=r["items"][0]["snippet"]["channelId"])


def resolve_channel(user_input):
    """Returns (channel, None) if found, or (None, candidates) for name search."""
    s = user_input.strip()

    if re.fullmatch(r"UC[\w-]{22}", s):
        return _channel_by(id=s), None

    if s.startswith("@") and "/" not in s:
        return _channel_by(forHandle=s), None

    if re.match(r"^(https?://)?(www\.|m\.)?(youtube\.com|youtu\.be)", s):
        if not s.startswith("http"):
            s = "https://" + s
        u = urlparse(s)
        parts = [p for p in u.path.split("/") if p]

        if u.netloc.endswith("youtu.be") and parts:
            return _from_video(parts[0]), None
        if parts and parts[0].startswith("@"):
            return _channel_by(forHandle=parts[0]), None
        if parts[:1] == ["channel"] and len(parts) > 1:
            return _channel_by(id=parts[1]), None
        if parts[:1] == ["user"] and len(parts) > 1:
            return _channel_by(forUsername=parts[1]), None
        if parts[:1] == ["shorts"] and len(parts) > 1:
            return _from_video(parts[1]), None
        if "v" in parse_qs(u.query):
            return _from_video(parse_qs(u.query)["v"][0]), None
        if parts[:1] == ["c"] and len(parts) > 1:
            s = parts[1]

    import fetcher; fetcher.units_used += 100; res = yt.search().list(part="snippet", q=s, type="channel", maxResults=5).execute()
    candidates = [
        {"id": i["snippet"]["channelId"], "title": i["snippet"]["title"]}
        for i in res.get("items", [])
    ]
    return None, candidates
