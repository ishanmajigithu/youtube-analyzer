import html
import re

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from googleapiclient.errors import HttpError

import fetcher
from analytics import add_metrics
from resolver import resolve_channel

# ---------- Palette ----------
INK, PANEL, LINE = "#101319", "#171b23", "#262c38"
TEXT, MUTED = "#e9edf3", "#8b94a7"
TEAL, AMBER, CORAL = "#3dd6c6", "#ffb54a", "#ff6b5e"

st.set_page_config(page_title="TubeScope", page_icon="📺", layout="wide")

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=DM+Sans:wght@400;500;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'DM Sans', sans-serif; color: {TEXT}; }}
.stApp {{ background: {INK}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2rem; max-width: 1280px; }}
section[data-testid="stSidebar"] {{ background: {PANEL}; border-right: 1px solid {LINE}; }}
h1, h2, h3, .display {{ font-family: 'Bricolage Grotesque', sans-serif; letter-spacing: -0.02em; }}

.brand {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 1.9rem; margin: 0; }}
.brand span {{ color: {TEAL}; }}
.tagline {{ color: {MUTED}; margin: 0 0 1.2rem 0; }}

.hero {{ border-radius: 18px; padding: 120px 28px 24px 28px; margin: 18px 0 0 0;
  background-size: cover; background-position: center; display: flex; gap: 20px; align-items: flex-end;
  border: 1px solid {LINE}; }}
.hero .avatar {{ width: 92px; height: 92px; border-radius: 50%; border: 3px solid {INK}; flex: none; }}
.hero .h-title {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 2rem; font-weight: 800; line-height: 1.1; }}
.hero .h-meta {{ color: {MUTED}; margin-top: 4px; }}
.hero .h-desc {{ color: #c3c9d6; margin-top: 8px; max-width: 70ch; font-size: .92rem; }}

.stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  border: 1px solid {LINE}; border-radius: 12px; background: {PANEL}; margin: 16px 0 8px 0; }}
.stat {{ padding: 16px 18px; border-right: 1px solid {LINE}; }}
.stat:last-child {{ border-right: none; }}
.stat .s-label {{ color: {MUTED}; font-size: .82rem; }}
.stat .s-value {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 1.7rem; font-weight: 700; margin-top: 2px; }}
.stat .s-sub {{ color: {MUTED}; font-size: .78rem; margin-top: 2px; }}

.note {{ border-left: 3px solid {TEAL}; background: {PANEL}; padding: 10px 14px; border-radius: 0 8px 8px 0; margin: 6px 0; }}
.note b {{ color: {TEAL}; }}

.vgrid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 18px; margin-top: 8px; }}
.vcard {{ text-decoration: none; color: {TEXT}; display: block; }}
.vcard .thumb {{ position: relative; border-radius: 8px; overflow: hidden; background: {PANEL}; aspect-ratio: 16/9; }}
.vcard .thumb img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.vcard .dur {{ position: absolute; right: 6px; bottom: 6px; background: rgba(0,0,0,.8); font-size: .75rem; padding: 1px 6px; border-radius: 4px; }}
.vcard .badge {{ position: absolute; left: 6px; top: 6px; background: {AMBER}; color: #1a1300; font-weight: 700; font-size: .78rem; padding: 2px 8px; border-radius: 4px; }}
.vcard .v-title {{ font-weight: 500; margin-top: 8px; line-height: 1.3; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
.vcard .v-meta {{ color: {MUTED}; font-size: .82rem; margin-top: 3px; }}

.stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid {LINE}; }}
.stTabs [data-baseweb="tab"] {{ padding: 8px 14px; color: {MUTED}; }}
.stTabs [aria-selected="true"] {{ color: {TEXT}; }}
.empty {{ border: 1px dashed {LINE}; border-radius: 12px; padding: 36px; color: {MUTED}; text-align: center; margin-top: 24px; }}
.empty b {{ color: {TEXT}; }}
</style>""", unsafe_allow_html=True)

st.markdown('''<style>
.stApp { background:
  radial-gradient(900px 500px at 8% -5%, rgba(176,124,255,.16), transparent 60%),
  radial-gradient(800px 500px at 100% 0%, rgba(61,214,198,.12), transparent 55%), #101319; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #1a1f2b, #141824); }

.brand { background: linear-gradient(90deg, #3dd6c6, #6aa8ff, #b07cff); -webkit-background-clip: text; background-clip: text; }
.brand, .brand span { -webkit-text-fill-color: transparent; }

.hero { box-shadow: 0 12px 40px rgba(106,168,255,.15); }
.hero .avatar { border-color: #3dd6c6; box-shadow: 0 0 0 5px rgba(61,214,198,.22); }

.stat { border-top: 3px solid transparent; }
.stat:nth-child(1) { border-top-color: #3dd6c6; }
.stat:nth-child(2) { border-top-color: #6aa8ff; }
.stat:nth-child(3) { border-top-color: #b07cff; }
.stat:nth-child(4) { border-top-color: #ff7ac6; }
.stat:nth-child(5) { border-top-color: #ffb54a; }
.stat:nth-child(6) { border-top-color: #ff6b5e; }
.stat:nth-child(7) { border-top-color: #2ecc9a; }

.stTabs [data-baseweb="tab-highlight"] { background: linear-gradient(90deg, #3dd6c6, #b07cff); height: 3px; }
.stTabs [aria-selected="true"] { color: #ffffff; font-weight: 700; }

.vcard .thumb { transition: transform .15s, box-shadow .15s; }
.vcard:hover .thumb { transform: translateY(-3px); box-shadow: 0 10px 26px rgba(61,214,198,.28); }
.vcard .badge { background: linear-gradient(90deg, #ffb54a, #ff7ac6); color: #1a0f00; }

.stTextInput input { border-radius: 12px; font-size: 1.05rem; padding: 12px 14px; }
.stTextInput input:focus { border-color: #3dd6c6; box-shadow: 0 0 0 2px rgba(61,214,198,.28); }
.stDownloadButton button { background: linear-gradient(90deg, #3dd6c6, #6aa8ff); color: #06222a; border: 0; font-weight: 700; }
.empty { border-color: #3dd6c6; background: rgba(61,214,198,.05); }
</style>''', unsafe_allow_html=True)

st.markdown("""<style>
.hero2 { border: 1px solid #262c38; border-radius: 18px; overflow: hidden; background: #171b23; margin-top: 18px; box-shadow: 0 12px 40px rgba(106,168,255,.15); }
.hero2 .banner { height: 150px; background-size: cover; background-position: center; background-color: #1c2a33; }
.hero2 .hbody { display: flex; gap: 20px; align-items: flex-start; padding: 0 26px 22px 26px; margin-top: -48px; }
.hero2 .hbody > div { padding-top: 58px; }
.hero2 .avatar { width: 96px; height: 96px; border-radius: 50%; border: 4px solid #171b23; box-shadow: 0 0 0 3px #3dd6c6; flex: none; background: #171b23; }
.hero2 .h-title { font-family: 'Bricolage Grotesque', sans-serif; font-size: 2rem; font-weight: 800; line-height: 1.1; }
.hero2 .h-meta { color: #8b94a7; margin-top: 4px; }
.hero2 .h-desc { color: #c3c9d6; margin-top: 8px; max-width: 70ch; font-size: .92rem; }
</style>""", unsafe_allow_html=True)

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
STOP = set("the a an and or of to in on for with is are was were be this that it you your my i we at by from as but not no so if how what why".split())
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# ---------- Helpers ----------
def human(n):
    if n is None or pd.isna(n):
        return "–"
    n = float(n)
    for suffix, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= div:
            return f"{n / div:.1f}{suffix}"
    return f"{n:.0f}"


def fmt_dur(sec):
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def style(fig, h=380):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=h, margin=dict(l=10, r=10, t=40, b=10), font=dict(family="DM Sans", color=TEXT),
        colorway=[TEAL, AMBER, CORAL, "#6aa8ff", "#b07cff", "#ff7ac6"],
    )
    fig.update_xaxes(gridcolor=LINE, zerolinecolor=LINE)
    fig.update_yaxes(gridcolor=LINE, zerolinecolor=LINE)
    return fig


def stat_strip(items):
    cells = "".join(
        f'<div class="stat"><div class="s-label">{l}</div><div class="s-value">{v}</div><div class="s-sub">{s}</div></div>'
        for l, v, s in items
    )
    st.markdown(f'<div class="stats">{cells}</div>', unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def hero(channel):
    sn = channel["snippet"]
    avatar = sn["thumbnails"].get("high", sn["thumbnails"]["default"])["url"]
    banner = channel.get("brandingSettings", {}).get("image", {}).get("bannerExternalUrl")
    bg = f"url('{banner}=w1600')" if banner else "linear-gradient(135deg,#1c2a33,#241d2e)"
    joined = pd.to_datetime(sn["publishedAt"]).strftime("%b %Y")
    country = f" · {sn['country']}" if sn.get("country") else ""
    desc = html.escape(sn.get("description", "")[:220])
    st.markdown(
        f'<div class="hero2"><div class="banner" style="background-image: {bg};"></div>'
        f'<div class="hbody"><img class="avatar" src="{avatar}">'
        f'<div><div class="h-title">{html.escape(sn["title"])}</div>'
        f'<div class="h-meta">{html.escape(sn.get("customUrl", ""))} · Joined {joined}{country}</div>'
        f'<div class="h-desc">{desc}</div></div></div></div>',
        unsafe_allow_html=True,
    )


def video_cards(d, show_score=False):
    cards = []
    for r in d.itertuples():
        badge = ""
        if show_score and not pd.isna(r.outlier_score):
            badge = f'<span class="badge">{r.outlier_score:.1f}x</span>'
        cards.append(
            f'<a class="vcard" href="https://www.youtube.com/watch?v={r.video_id}" target="_blank">'
            f'<div class="thumb"><img src="https://i.ytimg.com/vi/{r.video_id}/mqdefault.jpg">'
            f'<span class="dur">{fmt_dur(r.duration_sec)}</span>{badge}</div>'
            f'<div class="v-title">{html.escape(r.title)}</div>'
            f'<div class="v-meta">{human(r.views)} views · {r.published_at:%b %d, %Y}</div></a>'
        )
    st.markdown('<div class="vgrid">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def title_features(d):
    d = d.copy()
    d["title_len"] = d["title"].str.len()
    d["has_number"] = d["title"].str.contains(r"\d")
    d["has_question"] = d["title"].str.contains(r"\?")
    d["has_caps_word"] = d["title"].str.contains(r"\b[A-Z]{3,}\b")
    d["has_emoji"] = d["title"].apply(lambda t: bool(EMOJI.search(t)))
    return d


def word_table(d):
    words = {}
    for t, v in zip(d["title"], d["views"]):
        for w in set(re.findall(r"[a-zA-Z']{3,}", t.lower())):
            if w not in STOP:
                words.setdefault(w, []).append(v)
    rows = [{"word": w, "videos": len(v), "median_views": float(np.median(v))} for w, v in words.items() if len(v) >= 3]
    if not rows:
        return pd.DataFrame(columns=["word", "videos", "median_views"])
    return pd.DataFrame(rows).sort_values("median_views", ascending=False).head(15)


def make_insights(d):
    if len(d) < 8:
        return ["Load at least 8 videos to get reliable insights."]
    out = []
    wd = d.assign(day=d["local"].dt.day_name()).groupby("day")["views"].agg(["median", "count"])
    wd = wd[wd["count"] >= 3]
    if len(wd):
        out.append(f"<b>Best upload day:</b> {wd['median'].idxmax()}, with a median of {human(wd['median'].max())} views.")

    recent = d[d["published_at"] >= pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=90)]
    out.append(f"<b>Upload pace:</b> {len(recent) / (90 / 7):.1f} videos per week over the last 90 days.")

    buckets = pd.cut(d["title_len"], [0, 30, 50, 70, 300], labels=["under 30", "30-50", "50-70", "70+"])
    bl = d.groupby(buckets, observed=True)["views"].agg(["median", "count"])
    bl = bl[bl["count"] >= 3]
    if len(bl):
        out.append(f"<b>Best title length:</b> {bl['median'].idxmax()} characters performs best.")

    n_out = int(d["is_outlier"].sum())
    out.append(f"<b>Breakout videos:</b> {n_out} of {len(d)} ({n_out / len(d):.0%}) got at least 2.5x their usual views.")

    s = d.sort_values("published_at")
    if len(s) >= 20:
        last, prev = s["views"].tail(10).median(), s["views"].iloc[-20:-10].median()
        if prev > 0:
            ch = (last - prev) / prev
            out.append(f"<b>Recent trend:</b> the last 10 videos have a median of {human(last)} views, {ch:+.0%} versus the 10 before.")
    return out


def summary(ch, d):
    stt = ch["statistics"]
    return {
        "Channel": ch["snippet"]["title"],
        "Subscribers": int(stt.get("subscriberCount", 0)),
        "Total views": int(stt.get("viewCount", 0)),
        "Videos analyzed": len(d),
        "Median views": int(d["views"].median()),
        "Avg engagement %": round(float(d["engagement_rate"].mean()), 2),
        "Best breakout (x)": round(float(d["outlier_score"].max()), 1),
    }


@st.cache_data(show_spinner=False, ttl=3600)
def cached_resolve(query):
    return resolve_channel(query)


@st.cache_data(show_spinner="Loading videos...", ttl=3600)
def load(channel, max_videos):
    return add_metrics(fetcher.get_channel_data(channel, max_videos=max_videos))


def prepare(raw, tz):
    df = raw.copy()
    df["local"] = df["published_at"].dt.tz_convert(tz)
    df["engagement_rate"] = pd.to_numeric(df["engagement_rate"], errors="coerce")
    return title_features(df)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### Settings")
    max_videos = st.slider("Videos to analyze", 50, 500, 100, step=50)
    tz = st.selectbox("Timezone", ["Asia/Kolkata", "UTC", "America/New_York", "Europe/London"])
    period = st.selectbox("Period", ["All time", "Last 12 months", "Last 6 months", "Last 90 days"])
    rpm = st.slider("Assumed RPM (USD per 1,000 views)", 0.5, 15.0, 2.0, 0.5)
    st.caption("Links, @handles and video links cost almost nothing. Searching by name costs 100 API units.")
    units_slot = st.empty()
    download_slot = st.empty()

# ---------- Header + input ----------
st.markdown('<p class="brand">Tube<span>Scope</span></p><p class="tagline">Analyze any public YouTube channel from a link, an @handle or a name.</p>', unsafe_allow_html=True)
query = st.text_input("Channel", placeholder="Paste a channel link, @handle, video link or channel name", label_visibility="collapsed")

if not query:
    st.markdown('<div class="empty"><b>Start with a channel.</b><br>Try <code>@MrBeast</code> or paste any youtube.com link.</div>', unsafe_allow_html=True)
    st.stop()

try:
    channel, candidates = cached_resolve(query)
    if channel is None and candidates:
        names = {c["title"]: c["id"] for c in candidates}
        pick = st.radio("Which channel did you mean?", list(names), index=None, horizontal=True)
        if not pick:
            st.stop()
        channel, _ = cached_resolve(names[pick])
    if channel is None:
        st.error("No channel found. Check the spelling, or paste the channel link or @handle instead.")
        st.stop()
    raw = load(channel, max_videos)
except HttpError as e:
    if e.resp.status == 403:
        st.error("The daily API quota is used up, or the key is restricted. The quota resets at midnight Pacific Time.")
    else:
        st.error(f"YouTube API error: {e}")
    st.stop()

units_slot.metric("API units used (this session)", fetcher.units_used)

# ---------- Filters ----------
df = prepare(raw, tz)
days = {"Last 12 months": 365, "Last 6 months": 182, "Last 90 days": 90}.get(period)
if days:
    df = df[df["published_at"] >= pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)]

hero(channel)
kind = st.radio("Show", ["All videos", "Long-form", "Shorts"], horizontal=True)
if kind == "Long-form":
    df = df[~df["is_short"]]
elif kind == "Shorts":
    df = df[df["is_short"]]

if df.empty:
    st.warning("No videos match these filters. Try a longer period or switch to All videos.")
    st.stop()

download_slot.download_button("Download data (CSV)", df.drop(columns=["local"]).to_csv(index=False),
                              file_name="channel_videos.csv", mime="text/csv")

# ---------- Stat strip ----------
sn_stats = channel["statistics"]
subs = sn_stats.get("subscriberCount")
recent90 = df[df["published_at"] >= pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=90)]
est_rev = df["views"].sum() / 1000 * rpm
stat_strip([
    ("Subscribers", human(subs) if subs else "Hidden", "channel total"),
    ("Total views", human(sn_stats.get("viewCount", 0)), "channel total"),
    ("Videos analyzed", f"{len(df):,}", f"of {int(sn_stats.get('videoCount', 0)):,} published"),
    ("Median views", human(df["views"].median()), "per video"),
    ("Engagement", f"{df['engagement_rate'].mean():.2f}%", "likes + comments / views"),
    ("Uploads per week", f"{len(recent90) / (90 / 7):.1f}", "last 90 days"),
    ("Est. ad revenue", f"${human(est_rev)}", f"at ${rpm:.2f} RPM, estimate"),
])

tabs = st.tabs(["Overview", "Videos", "Breakouts", "Engagement", "Upload timing", "Titles", "Growth", "Compare"])

# ---------- Overview ----------
with tabs[0]:
    st.markdown("#### What stands out")
    for line in make_insights(df):
        note(line)

    s = df.sort_values("published_at")
    log_y = st.toggle("Log scale (easier to read for channels with huge hits)", value=True)
    fig = go.Figure()
    base = s[~s["is_outlier"]]
    hits = s[s["is_outlier"]]
    fig.add_trace(go.Scatter(x=base["local"], y=base["views"], mode="markers", name="Typical",
                             marker=dict(color=MUTED, size=7), text=base["title"], hovertemplate="%{text}<br>%{y:,} views<extra></extra>"))
    fig.add_trace(go.Scatter(x=hits["local"], y=hits["views"], mode="markers", name="Breakout",
                             marker=dict(color=AMBER, size=10), text=hits["title"], hovertemplate="%{text}<br>%{y:,} views<extra></extra>"))
    fig.add_trace(go.Scatter(x=s["local"], y=s["views"].rolling(10, min_periods=3).median(), mode="lines",
                             name="Rolling median (10 videos)", line=dict(color=TEAL, width=3)))
    fig.update_layout(title="Views per video over time")
    if log_y:
        fig.update_yaxes(type="log")
    st.plotly_chart(style(fig, 420), use_container_width=True)
    st.caption("Revenue is an estimate: YouTube does not publish creators' earnings. Adjust the RPM in the sidebar to match the channel's niche.")

# ---------- Videos ----------
with tabs[1]:
    c1, c2, c3 = st.columns([3, 2, 1])
    term = c1.text_input("Search titles", placeholder="Type a word from a title")
    order = c2.selectbox("Sort by", ["Most viewed", "Newest", "Highest engagement", "Biggest breakout"])
    count = c3.selectbox("Show", [12, 24, 48])
    v = df[df["title"].str.contains(term, case=False, regex=False)] if term else df
    sort_col = {"Most viewed": "views", "Newest": "published_at", "Highest engagement": "engagement_rate", "Biggest breakout": "outlier_score"}[order]
    v = v.sort_values(sort_col, ascending=False)
    if v.empty:
        st.info("No titles match that search.")
    else:
        video_cards(v.head(count), show_score=(order == "Biggest breakout"))
    with st.expander("Full table"):
        t = v.assign(watch="https://www.youtube.com/watch?v=" + v["video_id"])[
            ["title", "published_at", "views", "likes", "comments", "engagement_rate", "outlier_score", "watch"]]
        st.dataframe(t, use_container_width=True, hide_index=True, column_config={
            "watch": st.column_config.LinkColumn("Watch", display_text="Open"),
            "engagement_rate": st.column_config.NumberColumn("Engagement %", format="%.2f"),
            "outlier_score": st.column_config.NumberColumn("Breakout (x)", format="%.1f"),
        })

# ---------- Breakouts ----------
with tabs[2]:
    top = df.dropna(subset=["outlier_score"]).sort_values("outlier_score", ascending=False).head(8)
    if top.empty:
        st.info("Not enough earlier videos to compare against yet.")
    else:
        st.markdown("A breakout score of 3x means the video got three times the median views of the 20 videos before it.")
        video_cards(top.head(6), show_score=True)
        fig = px.bar(top, x="outlier_score", y="title", orientation="h", labels={"outlier_score": "Views vs. recent baseline (x)", "title": ""})
        fig.update_traces(marker_color=AMBER)
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(style(fig, 360), use_container_width=True)

# ---------- Engagement ----------
with tabs[3]:
    a, b = st.columns(2)
    fig = px.scatter(df, x="views", y="engagement_rate", hover_name="title", log_x=True,
                     labels={"engagement_rate": "Engagement rate (%)", "views": "Views"}, title="Views vs. engagement")
    fig.update_traces(marker=dict(color=TEAL, size=7))
    a.plotly_chart(style(fig), use_container_width=True)

    buckets = pd.cut(df["duration_sec"], [0, 60, 300, 600, 1200, 1e9], labels=["under 1 min", "1-5 min", "5-10 min", "10-20 min", "20+ min"])
    by_len = df.groupby(buckets, observed=True).agg(median_views=("views", "median"), videos=("video_id", "count")).reset_index()
    fig = px.bar(by_len, x="duration_sec", y="median_views", text="videos", title="Median views by video length",
                 labels={"duration_sec": "Length", "median_views": "Median views"})
    fig.update_traces(marker_color=TEAL, texttemplate="%{text} videos", textposition="outside")
    b.plotly_chart(style(fig), use_container_width=True)

    like_rate = (df["likes"].sum() / max(df["views"].sum(), 1)) * 100
    comment_rate = (df["comments"].sum() / max(df["views"].sum(), 1)) * 100
    note(f"<b>Overall:</b> {like_rate:.2f} likes and {comment_rate:.3f} comments per 100 views. Videos with hidden likes or turned-off comments count as zero, which can understate engagement.")

# ---------- Upload timing ----------
with tabs[4]:
    tmp = pd.DataFrame({"weekday": df["local"].dt.day_name(), "hour": df["local"].dt.hour, "views": df["views"]})
    pivot = tmp.pivot_table(index="weekday", columns="hour", values="views", aggfunc="median").reindex(index=DAYS, columns=range(24))
    fig = px.imshow(pivot, aspect="auto", color_continuous_scale=[[0, PANEL], [0.35, "#6aa8ff"], [0.7, "#b07cff"], [1, AMBER]],
                    labels={"x": "Hour of day", "y": "", "color": "Median views"})
    st.plotly_chart(style(fig, 360), use_container_width=True)
    stacked = pivot.stack()
    if len(stacked):
        day, hour = stacked.idxmax()
        note(f"<b>Strongest slot:</b> {day} at {hour}:00 ({tz}), with a median of {human(stacked.max())} views. Empty cells mean no uploads at that time, and cells with a single video are not conclusive.")

# ---------- Titles ----------
with tabs[5]:
    feats = {"Has a number": "has_number", "Is a question": "has_question", "Has an ALL-CAPS word": "has_caps_word", "Has an emoji": "has_emoji"}
    rows = []
    for label, col in feats.items():
        w, wo = df[df[col]], df[~df[col]]
        if len(w) >= 3 and len(wo) >= 3 and wo["views"].median() > 0:
            rows.append({"Feature": label, "Lift": w["views"].median() / wo["views"].median(), "Videos with it": len(w)})
    a, b = st.columns(2)
    if rows:
        lift = pd.DataFrame(rows)
        fig = px.bar(lift, x="Feature", y="Lift", text="Videos with it", title="Median views with vs. without (1.0 = no difference)")
        fig.update_traces(marker_color=[TEAL if x >= 1 else CORAL for x in lift["Lift"]], texttemplate="%{text} videos", textposition="outside")
        fig.add_hline(y=1, line_dash="dot", line_color=MUTED)
        a.plotly_chart(style(fig), use_container_width=True)
    else:
        a.info("Not enough videos with and without each title feature to compare.")

    fig = px.scatter(df, x="title_len", y="views", hover_name="title", log_y=True, title="Title length vs. views",
                     labels={"title_len": "Characters in title", "views": "Views"})
    fig.update_traces(marker=dict(color=AMBER, size=7))
    b.plotly_chart(style(fig), use_container_width=True)

    wt = word_table(df)
    st.markdown("#### Words that appear in strong titles")
    if wt.empty:
        st.info("No word appears in at least 3 titles yet. Load more videos.")
    else:
        fig = px.bar(wt, x="median_views", y="word", orientation="h", text="videos", labels={"median_views": "Median views", "word": ""})
        fig.update_traces(marker_color=TEAL, texttemplate="%{text} videos")
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(style(fig, 420), use_container_width=True)
        st.caption("Only words used in at least 3 titles are shown. This shows correlation, not cause.")

# ---------- Growth ----------
with tabs[6]:
    monthly = df.set_index("published_at").resample("MS").agg(videos=("video_id", "count"), views=("views", "sum")).reset_index()
    a, b = st.columns(2)
    fig = px.bar(monthly, x="published_at", y="videos", title="Videos uploaded per month", labels={"published_at": "", "videos": "Videos"})
    fig.update_traces(marker_color=AMBER)
    a.plotly_chart(style(fig), use_container_width=True)

    monthly["cumulative_views"] = monthly["views"].cumsum()
    fig = px.area(monthly, x="published_at", y="cumulative_views", title="Cumulative views from these videos", labels={"published_at": "", "cumulative_views": "Views"})
    fig.update_traces(line_color=TEAL, fillcolor="rgba(61,214,198,.18)")
    b.plotly_chart(style(fig), use_container_width=True)

    gaps = df.sort_values("published_at")["published_at"].diff().dt.total_seconds().div(86400).dropna()
    if len(gaps):
        note(f"<b>Consistency:</b> a typical gap between uploads is {gaps.median():.1f} days, and the longest break was {gaps.max():.0f} days.")

# ---------- Compare ----------
with tabs[7]:
    q2 = st.text_input("Second channel (link or @handle)", placeholder="@PewDiePie", key="compare_query")
    if q2:
        try:
            ch2, cand2 = cached_resolve(q2)
            if ch2 is None:
                st.warning("Use an exact @handle or channel link to compare. Name searches can match several channels.")
            else:
                d2 = prepare(load(ch2, max_videos), tz)
                table = pd.DataFrame([summary(channel, prepare(raw, tz)), summary(ch2, d2)]).set_index("Channel")
                st.dataframe(table.T, use_container_width=True)
                long = table[["Median views", "Subscribers"]].reset_index().melt(id_vars="Channel")
                fig = px.bar(long, x="variable", y="value", color="Channel", barmode="group", log_y=True, labels={"variable": "", "value": ""})
                st.plotly_chart(style(fig, 340), use_container_width=True)
                units_slot.metric("API units used (this session)", fetcher.units_used)
        except HttpError as e:
            st.error(f"Could not load the second channel: {e}")
    else:
        st.markdown('<div class="empty"><b>Compare two channels.</b><br>Enter a second @handle or link to see them side by side.</div>', unsafe_allow_html=True)
