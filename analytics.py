import re

import pandas as pd


def _seconds(iso):
    """Convert an ISO 8601 duration like PT1H2M3S to seconds."""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    d, h, mi, s = [int(x) if x else 0 for x in m.groups()]
    return d * 86400 + h * 3600 + mi * 60 + s


def add_metrics(df, baseline_n=20, short_max_seconds=180):
    df = df.copy()
    df["published_at"] = pd.to_datetime(df["published_at"], utc=True)
    df = df.sort_values("published_at").reset_index(drop=True)

    # Engagement rate (%)
    df["engagement_rate"] = (df["likes"] + df["comments"]) / df["views"].replace(0, pd.NA) * 100

    # Short-form vs long-form
    df["duration_sec"] = df["duration"].apply(_seconds)
    df["is_short"] = df["duration_sec"] <= short_max_seconds

    # Outlier score: views / median views of the previous N videos
    baseline = df["views"].shift(1).rolling(baseline_n, min_periods=5).median()
    df["outlier_score"] = df["views"] / baseline
    df["is_outlier"] = df["outlier_score"] >= 2.5

    # Views per day since upload (view velocity)
    age_days = (pd.Timestamp.now(tz="UTC") - df["published_at"]).dt.total_seconds() / 86400
    df["views_per_day"] = df["views"] / age_days.clip(lower=1)
    return df


def upload_heatmap(df, tz="UTC", metric="views"):
    """Average views by weekday (rows) and hour (columns)."""
    local = df["published_at"].dt.tz_convert(tz)
    tmp = pd.DataFrame({"weekday": local.dt.day_name(), "hour": local.dt.hour, metric: df[metric]})
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = tmp.pivot_table(index="weekday", columns="hour", values=metric, aggfunc="mean")
    return pivot.reindex(order)
