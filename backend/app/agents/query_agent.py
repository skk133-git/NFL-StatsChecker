import os
import json
from unittest import result

from dotenv import load_dotenv
from groq import Groq

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../.env"))

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from backend/.env")

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-120b"

TEAM_ALIASES = {
    "ARI": ["arizona", "arizona cardinals", "cardinals"],
    "ATL": ["atlanta", "atlanta falcons", "falcons"],
    "BAL": ["baltimore", "baltimore ravens", "ravens"],
    "BUF": ["buffalo", "buffalo bills", "bills"],
    "CAR": ["carolina", "carolina panthers", "panthers"],
    "CHI": ["chicago", "chicago bears", "bears"],
    "CIN": ["cincinnati", "cincinnati bengals", "bengals"],
    "CLE": ["cleveland", "cleveland browns", "browns"],
    "DAL": ["dallas", "dallas cowboys", "cowboys"],
    "DEN": ["denver", "denver broncos", "broncos"],
    "DET": ["detroit", "detroit lions", "lions"],
    "GB": ["green bay", "green bay packers", "packers"],
    "HOU": ["houston", "houston texans", "texans"],
    "IND": ["indianapolis", "indianapolis colts", "colts"],
    "JAX": ["jacksonville", "jacksonville jaguars", "jaguars"],
    "KC": ["kansas city", "kansas city chiefs", "chiefs"],
    "LA": ["la rams", "los angeles rams", "rams"],
    "LAC": ["la chargers", "los angeles chargers", "chargers"],
    "LV": ["las vegas", "las vegas raiders", "raiders"],
    "MIA": ["miami", "miami dolphins", "dolphins"],
    "MIN": ["minnesota", "minnesota vikings", "vikings"],
    "NE": ["new england", "new england patriots", "patriots"],
    "NO": ["new orleans", "new orleans saints", "saints"],
    "NYG": ["new york giants", "giants"],
    "NYJ": ["new york jets", "jets"],
    "PHI": ["philadelphia", "philadelphia eagles", "eagles"],
    "PIT": ["pittsburgh", "pittsburgh steelers", "steelers"],
    "SEA": ["seattle", "seattle seahawks", "seahawks"],
    "SF": ["san francisco", "san francisco 49ers", "49ers"],
    "TB": ["tampa bay", "tampa bay buccaneers", "buccaneers"],
    "TEN": ["tennessee", "tennessee titans", "titans"],
    "WAS": ["washington", "washington commanders", "commanders"],
}


def normalize_team(team):
    if not team:
        return None

    value = team.strip().lower()

    for abbreviation, aliases in TEAM_ALIASES.items():
        if value == abbreviation.lower() or value in aliases:
            return abbreviation

    raise ValueError(f"Could not recognize NFL team: {team}")


def interpret_query(user_query: str) -> dict:
    prompt = f"""
You are an NFL statistics query interpreter.

Extract these fields from the user's question:

- category: rushing, passing, or receiving. Default to passing.
- season: NFL season year, default 2025.
- limit: number of players requested, default 10.
- player: first player name, or null.
- player2: second player name for a player comparison, or null.
- statistic: yards, touchdowns, receptions, or interceptions.
- team: opponent NFL team name or abbreviation for player-versus-team searches, or null.
- team1: first NFL team for team-versus-team searches, or null.
- team2: second NFL team for team-versus-team searches, or null.

Rules:
- For player-versus-team questions, identify the player and opposing team.
- Do not confuse a player's current team with the opponent.
- For player comparisons, identify both player names.
- For team-versus-team questions, identify both NFL teams.
- Team-versus-team questions must have team1 and team2 populated.
- Do not interpret team names as player names.
- For single-player questions, player2 must be null.
- For team-versus-team questions, player, player2, and team must be null.
- If no statistic is specified, use yards.

Return ONLY one valid JSON object.

Example player question:
{{
    "category": "passing",
    "season": 2024,
    "limit": 10,
    "player": "Josh Allen",
    "player2": null,
    "team": null,
    "team1": null,
    "team2": null,
    "statistic": "yards"
}}

Example player-versus-team question:
{{
    "category": "passing",
    "season": 2024,
    "limit": 10,
    "player": "Patrick Mahomes",
    "player2": null,
    "team": "BUF",
    "team1": null,
    "team2": null,
    "statistic": "yards"
}}

Example team-versus-team question:
{{
    "category": "passing",
    "season": 2024,
    "limit": 10,
    "player": null,
    "player2": null,
    "team": null,
    "team1": "BUF",
    "team2": "KC",
    "statistic": "yards"
}}

User question: {user_query}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Extract NFL query parameters. Return only JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )

    content = response.choices[0].message.content

    try:
        result = json.loads(content)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("AI returned an invalid response.")

    allowed_categories = {"rushing", "passing", "receiving"}
    allowed_statistics = {"yards", "touchdowns", "receptions", "interceptions"}
    statistic_aliases = {
        "passing_yards": "yards",
        "rushing_yards": "yards",
        "receiving_yards": "yards",
        "passing_tds": "touchdowns",
        "rushing_tds": "touchdowns",
        "receiving_tds": "touchdowns",
        "tds": "touchdowns",
        "td": "touchdowns",
        "yards": "yards",
        "touchdowns": "touchdowns",
        "receptions": "receptions",
        "interceptions": "interceptions",
    }
    statistic_value = result.get("statistic") or "yards"
    result["statistic"] = statistic_aliases.get(
        str(statistic_value).lower(), statistic_value
    )

    if result.get("category") not in allowed_categories:
        raise ValueError("Unsupported statistics category.")

    statistic = result.get("statistic", "yards")

    if result.get("statistic") not in allowed_statistics:
        raise ValueError("Unsupported statistic.")

    if not isinstance(result.get("season"), int):
        raise ValueError("Invalid season.")

    if not isinstance(result.get("limit"), int) or not 1 <= result["limit"] <= 100:
        raise ValueError("Invalid result limit.")

    if result.get("player2") is not None and not isinstance(result["player2"], str):
        raise ValueError("Invalid second player.")
    if result.get("player") is not None and not isinstance(result["player"], str):
        raise ValueError("Invalid player.")

    team = result.get("team")
    team1 = result.get("team1")
    team2 = result.get("team2")

    result["team"] = normalize_team(team)
    result["team1"] = normalize_team(team1)
    result["team2"] = normalize_team(team2)

    if (result["team1"] is None) != (result["team2"] is None):
        raise ValueError("Both teams are required for a team matchup.")

    if result["team1"] and result["team1"] == result["team2"]:
        raise ValueError("Please provide two different teams.")

    return result
