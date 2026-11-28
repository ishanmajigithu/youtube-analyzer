from resolver import resolve_channel
import fetcher

ch, _ = resolve_channel("@MrBeast")
df = fetcher.get_channel_data(ch, max_videos=100)

print(len(df), "videos loaded")
top = df.sort_values("views", ascending=False)
print(top[["title", "views", "likes", "comments"]].head(5).to_string(index=False))
print("API units used by fetcher this run:", fetcher.units_used)
