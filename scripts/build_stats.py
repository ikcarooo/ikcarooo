"""Gera o card de estatísticas a partir da API GraphQL do GitHub."""
import json
import os
import urllib.request

from common import box, save, text

QUERY = """query($login: String!) { user(login: $login) {
  followers { totalCount }
  repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
  contributionsCollection { contributionCalendar { totalContributions } }
} }"""


def fetch_stats(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", body,
        {"Authorization": f"Bearer {token}", "User-Agent": "profile-builder"})
    response = json.load(urllib.request.urlopen(request, timeout=30))
    if "errors" in response:
        raise RuntimeError(response["errors"])
    user = response["data"]["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    return [("Contribuições no ano", calendar["totalContributions"]),
            ("Repositórios públicos", user["repositories"]["totalCount"]),
            ("Seguidores", user["followers"]["totalCount"])]


def stats_card(stats):
    parts = []
    for index, (label, value) in enumerate(stats):
        x = 24 + index * 268
        parts += [box(x, 56, 256, 100),
                  text(x + 128, 104, str(value), 34, "#b5370f", "middle", 700),
                  text(x + 128, 136, label, 14, "#3f5a3a", "middle")]
    save("stats.svg", 180, "ESTATÍSTICAS", parts)


if __name__ == "__main__":
    stats_card(fetch_stats(os.environ.get("GH_LOGIN", "ikcarooo"), os.environ["GH_TOKEN"]))
