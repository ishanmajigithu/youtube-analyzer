import os
from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()
yt = build("youtube", "v3", developerKey=os.getenv("YOUTUBE_API_KEY"))

r = yt.channels().list(part="snippet,statistics", forHandle="@MrBeast").execute()
ch = r["items"][0]
print(ch["snippet"]["title"], ch["statistics"]["subscriberCount"])
