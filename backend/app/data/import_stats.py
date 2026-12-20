import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

START_YEAR = 1999
END_YEAR = 2025
DATABASE_NAME = "nfl_stats"

URL = (
    "https://github.com/nflverse/nflverse-data/releases/download/"
    "stats_player/stats_player_week_{}.csv"
)

COLUMNS = [
    "player_id",
    "player_name",
    "player_display_name",
    "position",
    "recent_team",
    "opponent_team",
    "season",
    "season_type",
    "week",
    "game_id",
    "passing_yards",
    "passing_tds",
    "interceptions",
    "rushing_yards",
    "rushing_tds",
    "receptions",
    "targets",
    "receiving_yards",
    "receiving_tds",
]

SOURCE_MAPPING = {
    "player_id": "player_id",
    "player_name": "player_name",
    "player_display_name": "player_display_name",
    "position": "position",
    "recent_team": "team",
    "opponent_team": "opponent_team",
    "season": "season",
    "season_type": "season_type",
    "week": "week",
    "game_id": "game_id",
    "passing_yards": "passing_yards",
    "passing_tds": "passing_tds",
    "interceptions": "passing_interceptions",
    "rushing_yards": "rushing_yards",
    "rushing_tds": "rushing_tds",
    "receptions": "receptions",
    "targets": "targets",
    "receiving_yards": "receiving_yards",
    "receiving_tds": "receiving_tds",
}


def import_stats():
    connection = psycopg2.connect(dbname=DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("TRUNCATE TABLE player_game_stats RESTART IDENTITY")
    connection.commit()

    total_rows = 0

    for year in range(START_YEAR, END_YEAR + 1):
        print(f"Downloading {year} statistics...")

        url = URL.format(year)
        df = pd.read_csv(url, low_memory=False)

        available = {
            target: source
            for target, source in SOURCE_MAPPING.items()
            if source in df.columns
        }

        for column in COLUMNS:
            if column not in available:
                df[column] = None

        selected = pd.DataFrame(
            {
                target: df[source] if source in df.columns else None
                for target, source in SOURCE_MAPPING.items()
            }
        )

        selected = selected[COLUMNS]
        selected = selected.astype(object).where(pd.notna(selected), None)

        rows = list(selected.itertuples(index=False, name=None))

        insert_query = """
            INSERT INTO player_game_stats (
                player_id, player_name, player_display_name,
                position, recent_team, opponent_team,
                season, season_type, week, game_id,
                passing_yards, passing_tds, interceptions,
                rushing_yards, rushing_tds, receptions,
                targets, receiving_yards, receiving_tds
            )
            VALUES %s
        """

        for start in range(0, len(rows), 5000):
            batch = rows[start : start + 5000]
            execute_values(cursor, insert_query, batch)
            connection.commit()

        total_rows += len(rows)
        print(f"Imported {len(rows):,} rows for {year}")

    cursor.close()
    connection.close()

    print(f"\nImport complete! Total rows: {total_rows:,}")


if __name__ == "__main__":
    import_stats()
