import json, os, urllib.request
from datetime import date, datetime, timedelta, timezone

USER = os.environ["USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]
PATH = "profile-3d-contrib/profile-core.svg"

def query(q, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)["data"]["user"]["contributionsCollection"]

years = query(
    "query($u:String!){user(login:$u){contributionsCollection{contributionYears}}}",
    {"u": USER},
)["contributionYears"]

today = datetime.now(timezone.utc).date()
days, total = {}, 0
for y in years:
    cal = query(
        "query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){"
        "contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}",
        {"u": USER, "f": f"{y}-01-01T00:00:00Z", "t": f"{y}-12-31T23:59:59Z"},
    )["contributionCalendar"]
    total += cal["totalContributions"]
    for week in cal["weeks"]:
        for d in week["contributionDays"]:
            day = date.fromisoformat(d["date"])
            if day <= today:
                days[day] = d["contributionCount"]

longest = run = 0
for day in sorted(days):
    run = run + 1 if days[day] else 0
    longest = max(longest, run)

# A day with no commits yet does not break the streak until it ends
day = today if days.get(today) else today - timedelta(days=1)
current = 0
while days.get(day):
    current += 1
    day -= timedelta(days=1)

def column(x, value, label, colour="#f4ffe8"):
    return (f'<text x="{x}" y="90" font-size="46" font-weight="bold" fill="{colour}">{value}</text>'
            f'<text x="{x}" y="130" font-size="15" fill="#a9bf92">{label}</text>')

card = (
    '<svg x="260" y="10" width="480" height="180" viewBox="0 0 480 180" text-anchor="middle">'
    '<rect x="1" y="1" width="478" height="178" rx="14" fill="#050704" stroke="#3d5c16"/>'
    + column(80, total, "Total contributions")
    + column(240, current, "Current streak (days)", "#b6ff3b")
    + column(400, longest, "Longest streak (days)")
    + "</svg>"
)

svg = open(PATH, encoding="utf-8").read()
end = svg.rindex("</svg>")
open(PATH, "w", encoding="utf-8").write(svg[:end] + card + svg[end:])
