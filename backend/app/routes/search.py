from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.agents.query_agent import interpret_query
from app.services.stats_service import (
    get_stat_leaders,
    get_player_stats,
    compare_players,
    get_player_vs_team,
    get_team_vs_team,
    get_player_game_log,
    get_team_season_records,
)

from app.services.stats_service import (
    get_rushing_leaders,
    get_passing_leaders,
    get_receiving_leaders,
)

router = APIRouter()


@router.get("/leaderboard/rushing")
def rushing_leaderboard(
    season: int = Query(default=2023, ge=1999, le=2025),
    limit: int = Query(default=10, ge=1, le=100),
):
    try:
        results = get_rushing_leaders(season, limit)

        return {
            "season": season,
            "stat": "rushing_yards",
            "count": len(results),
            "results": results,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/leaderboard/passing")
def passing_leaderboard(
    season: int = Query(default=2023, ge=1999, le=2025),
    limit: int = Query(default=10, ge=1, le=100),
):
    try:
        results = get_passing_leaders(season, limit)

        return {
            "season": season,
            "stat": "passing_yards",
            "count": len(results),
            "results": results,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/leaderboard/receiving")
def receiving_leaderboard(
    season: int = Query(default=2023, ge=1999, le=2025),
    limit: int = Query(default=10, ge=1, le=100),
):
    try:
        results = get_receiving_leaders(season, limit)

        return {
            "season": season,
            "stat": "receiving_yards",
            "count": len(results),
            "results": results,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


class NaturalLanguageQuery(BaseModel):
    query: str


@router.post("/query")
def natural_language_query(request: NaturalLanguageQuery):
    try:
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="Please enter a question.")

        # Step 1: Interpret the user's question using Groq.
        interpretation = interpret_query(request.query)

        category = interpretation["category"]
        season = interpretation["season"]
        limit = interpretation["limit"]
        statistic = interpretation["statistic"]
        player = interpretation.get("player")
        player2 = interpretation.get("player2")
        team = interpretation.get("team")
        team1 = interpretation.get("team1")
        team2 = interpretation.get("team2")

        # Step 2: Validate the season.
        if not 1999 <= season <= 2025:
            raise HTTPException(
                status_code=400, detail="Season must be between 1999 and 2025."
            )
        if team1 and team2:
            results = get_team_vs_team(team1, team2, season)

            return {
                "question": request.query,
                "interpretation": interpretation,
                "result_type": "team_matchup",
                "season": season,
                "category": category,
                "statistic": statistic,
                "count": results["games"],
                "results": results,
            }
        if player and any(
            phrase in request.query.lower()
            for phrase in ["game log", "game-by-game", "every game", "weekly stats"]
        ):
            results = get_player_game_log(player, season)

            return {
                "question": request.query,
                "interpretation": interpretation,
                "result_type": "player_game_log",
                "season": season,
                "category": category,
                "count": results["games"],
                "results": results,
            }
        # Step 3: Handle player comparisons.
        if not player and not player2 and not team and not team1 and not team2:
            results = get_stat_leaders(category, season, limit, statistic)

            return {
                "question": request.query,
                "interpretation": interpretation,
                "result_type": "leaderboard",
                "season": season,
                "category": category,
                "statistic": statistic,
                "count": len(results),
                "results": results,
            }

            # Step 4: Handle player versus team searches.
        elif player and team:
            results = get_player_vs_team(player, team, season)
            result_type = "matchup"

            return {
                "question": request.query,
                "interpretation": interpretation,
                "result_type": result_type,
                "season": season,
                "category": category,
                "statistic": statistic,
                "count": results["games"],
                "results": results,
            }

        elif player:
            results = get_player_stats(player, season)
            result_type = "player"

            return {
                "question": request.query,
                "interpretation": interpretation,
                "result_type": result_type,
                "season": season,
                "category": category,
                "statistic": statistic,
                "results": results,
            }

        else:
            raise HTTPException(
                status_code=400,
                detail="Could not identify a player or team in your question.",
            )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/teams/records")
def team_season_records(
    season: int = Query(2025, ge=1999, le=2025), game_type: str = Query("REG")
):
    if game_type not in ("REG", "POST"):
        raise HTTPException(status_code=400, detail="Game type must be REG or POST.")

    try:
        return get_team_season_records(season, game_type)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
