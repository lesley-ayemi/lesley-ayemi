import json, os, urllib.request
from datetime import date

USER = os.environ["USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]
DAYS = 31

query = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
)
weeks = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
days = [d for w in weeks for d in w["contributionDays"]][-DAYS:]
counts = [d["contributionCount"] for d in days]

W, H, L, R, T, B = 1000, 300, 50, 20, 50, 40
pw, ph = W - L - R, H - T - B
top = max(max(counts), 4)
xs = [L + i * pw / (DAYS - 1) for i in range(DAYS)]
ys = [T + ph - c / top * ph for c in counts]
line = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
area = f"M{L},{T+ph} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys)) + f" L{L+pw},{T+ph} Z"

grid = ""
for i in range(5):
    v = round(top * i / 4)
    y = T + ph - i / 4 * ph
    grid += f'<line x1="{L}" x2="{L+pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#2a2e45"/>'
    grid += f'<text x="{L-10}" y="{y+4:.1f}" text-anchor="end" fill="#787c99" font-size="12">{v}</text>'
labels = "".join(
    f'<text x="{xs[i]:.1f}" y="{H-15}" text-anchor="middle" fill="#787c99" font-size="12">{date.fromisoformat(days[i]["date"]).day}</text>'
    for i in range(0, DAYS, 3)
)
dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#bb9af7"/>' for x, y in zip(xs, ys))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<rect width="{W}" height="{H}" rx="8" fill="#1a1b27"/>
<text x="{W/2}" y="30" text-anchor="middle" fill="#70a5fd" font-size="18">{USER}'s contributions, last {DAYS} days</text>
{grid}
<path d="{area}" fill="#7F77DD" fill-opacity="0.25"/>
<polyline points="{line}" fill="none" stroke="#7F77DD" stroke-width="2.5"/>
{dots}{labels}
</svg>'''

os.makedirs("profile-3d-contrib", exist_ok=True)
with open("profile-3d-contrib/activity-graph.svg", "w") as f:
    f.write(svg)
