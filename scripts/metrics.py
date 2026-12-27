"""Builds assets/metrics.svg from the GitHub GraphQL API (no third-party services)."""
import json, os, urllib.request
from html import escape

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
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
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    langs = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 260" font-family="Segoe UI,Helvetica,Arial,sans-serif">',
           '<rect width="900" height="260" rx="16" fill="#1A1A2E"/>']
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
        out.append(f'<rect x="470" y="{y-9}" width="330" height="8" rx="4" fill="#2C2C48"/>'
                   f'<rect x="470" y="{y-9}" width="{max(4, 330*pct/100):.0f}" height="8" rx="4" fill="#C9A84C"/>')
        text(815, y, f"{pct:.1f}%")
    peak, step = max(weeks or [0]) or 1, 836 / max(len(weeks), 1)
    for i, n in enumerate(weeks):
        h = 2 + 48 * n / peak
        out.append(f'<rect x="{32+i*step:.1f}" y="{238-h:.1f}" width="{step-4:.1f}" height="{h:.1f}" rx="2" fill="#A87C2A"/>')
    text(32, 180, "Weekly activity", 12)
    return "".join(out) + "</svg>"

if __name__ == "__main__":
    svg = render(fetch(os.environ["LOGIN"], os.environ["GITHUB_TOKEN"]))
    with open("assets/metrics.svg", "w", encoding="utf-8") as f:
        f.write(svg)
