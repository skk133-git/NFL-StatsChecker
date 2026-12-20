import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

DATABASE_NAME = "nfl_stats"

START_YEAR = 1999
END_YEAR = 2025

URL = "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"


def import_games():
    print("Downloading NFL schedule data...")

    df = pd.read_csv(URL)

    # Keep seasons 1999 through 2025
    df = df[
        (df["season"] >= START_YEAR)
        & (df["season"] <= END_YEAR)
        & (df["game_type"] != "PRE")
    ]

    columns = [
        "game_id",
        "season",
        "game_type",
        "week",
        "gameday",
        "home_team",
        "away_team",
        "home_score",
        "away_score",
    ]

    selected = df[columns].copy()

    selected = selected.rename(columns={"gameday": "game_date"})

    selected = selected.astype(object).where(pd.notna(selected), None)

    rows = list(selected.itertuples(index=False, name=None))

    connection = psycopg2.connect(dbname=DATABASE_NAME)
    cursor = connection.cursor()

    insert_query = """
        INSERT INTO games (
    game_id,
    season,
    game_type,
    week,
    game_date,
    home_team,
    away_team,
    home_score,
    away_score
)
        VALUES %s
        ON CONFLICT (game_id)
        DO UPDATE SET
            game_type = EXCLUDED.game_type,
            home_score = EXCLUDED.home_score,
            away_score = EXCLUDED.away_score,
            game_date = EXCLUDED.game_date,
            home_team = EXCLUDED.home_team,
            away_team = EXCLUDED.away_team;
    """
    cursor.execute("DELETE FROM games")
    execute_values(cursor, insert_query, rows)

    connection.commit()

    print(f"Imported {len(rows):,} games.")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    import_games()
