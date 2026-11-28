from resolver import resolve_channel
import fetcher
from analytics import add_metrics, upload_heatmap

ch, _ = resolve_channel("@MrBeast")
df = add_metrics(fetcher.get_channel_data(ch, max_videos=100))

print("Short-form videos:", int(df["is_short"].sum()), "| Long-form:", int((~df["is_short"]).sum()))
print("Average engagement rate: %.2f%%" % df["engagement_rate"].mean())

print("\nTop outliers (views vs. recent baseline):")
cols = ["title", "views", "outlier_score"]
print(df.sort_values("outlier_score", ascending=False)[cols].head(5).to_string(index=False))

print("\nBest weekday by average views (UTC):")
print(upload_heatmap(df).mean(axis=1).sort_values(ascending=False).round(0))
