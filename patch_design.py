p = "app.py"
s = open(p, encoding="utf-8-sig").read()

if "radial-gradient(900px" in s:
    print("Design already applied. Nothing to do.")
    raise SystemExit

css = """st.markdown('''<style>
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

"""

marker = "EMOJI = re.compile"
ok = []
if marker in s:
    s = s.replace(marker, css + marker, 1)
    ok.append("page styles")

old1 = 'colorway=[TEAL, AMBER, CORAL, "#6aa8ff"],'
new1 = 'colorway=[TEAL, AMBER, CORAL, "#6aa8ff", "#b07cff", "#ff7ac6"],'
if old1 in s:
    s = s.replace(old1, new1)
    ok.append("chart colors")

old2 = "color_continuous_scale=[[0, PANEL], [1, TEAL]]"
new2 = 'color_continuous_scale=[[0, PANEL], [0.35, "#6aa8ff"], [0.7, "#b07cff"], [1, AMBER]]'
if old2 in s:
    s = s.replace(old2, new2)
    ok.append("heatmap colors")

open(p, "w", encoding="utf-8").write(s)
print("Applied:", ", ".join(ok) if ok else "nothing (is this the new app.py?)")
