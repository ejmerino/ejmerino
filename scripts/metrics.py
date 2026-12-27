"""Builds assets/metrics.svg from the GitHub GraphQL API (no third-party services)."""
import json, os, urllib.request
from html import escape

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionLevel}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""

def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        {"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]

def render(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    langs = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            if e["node"]["name"] in ("CMake", "Makefile", "Procfile"):
                continue
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 354" font-family="Segoe UI,Helvetica,Arial,sans-serif">',
           '<rect width="900" height="354" rx="20" fill="#0B0C14" stroke="#2A2B40"/>']
    def text(x, y, s, size=14, fill="#F7F3EB"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{escape(str(s))}</text>')
    text(32, 52, cal["totalContributions"], 34, "#C9A84C")
    text(32, 74, "contributions, last 12 months")
    text(32, 122, user["repositories"]["totalCount"], 34, "#C9A84C")
    text(32, 144, "public repositories")
    text(330, 40, "Top languages", 16, "#C9A84C")
    for i, (name, size) in enumerate(top):
        y, pct = 66 + i * 24, size * 100 / total
        text(330, y, name)
        out.append(f'<rect x="470" y="{y-9}" width="330" height="8" rx="4" fill="#2A2B40"/>'
                   f'<rect x="470" y="{y-9}" width="{max(4, 330*pct/100):.0f}" height="8" rx="4" fill="#C9A84C"/>')
        text(815, y, f"{pct:.1f}%")
    levels = {"NONE": "#1C1D2C", "FIRST_QUARTILE": "#4F421F", "SECOND_QUARTILE": "#85692A",
              "THIRD_QUARTILE": "#C9A84C", "FOURTH_QUARTILE": "#F6E3A8"}
    month, last_x = None, -100
    for i, week in enumerate(cal["weeks"][-53:]):
        x = 26 + i * 16
        first = week["contributionDays"][0]["date"]
        if first[5:7] != month:
            month = first[5:7]
            if i and x - last_x >= 40 and x < 850:
                text(x, 190, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(month) - 1], 12, "#9CA0B8")
                last_x = x
        for day in week["contributionDays"]:
            out.append(f'<rect x="{x}" y="{200 + day["weekday"] * 16}" width="13" height="13" rx="3" fill="{levels[day["contributionLevel"]]}"/>')
    text(720, 336, "Less", 12, "#9CA0B8")
    for i, color in enumerate(levels.values()):
        out.append(f'<rect x="{752 + i * 16}" y="326" width="13" height="13" rx="3" fill="{color}"/>')
    text(836, 336, "More", 12, "#9CA0B8")
    return "".join(out) + "</svg>"

if __name__ == "__main__":
    svg = render(fetch(os.environ["LOGIN"], os.environ["GITHUB_TOKEN"]))
    with open("assets/metrics.svg", "w", encoding="utf-8") as f:
        f.write(svg)
