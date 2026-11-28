from resolver import resolve_channel

tests = [
    "@MrBeast",
    "https://www.youtube.com/@MrBeast",
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "PewDiePie",
]

for t in tests:
    ch, candidates = resolve_channel(t)
    if ch:
        print(f"{t!r} -> {ch['snippet']['title']} ({ch['statistics']['subscriberCount']} subs)")
    else:
        print(f"{t!r} -> candidates:", [c['title'] for c in candidates])
