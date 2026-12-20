from app.database.connection import get_connection


def get_rushing_leaders(season: int, limit: int = 10):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COALESCE(player_display_name, player_name) AS player,
                MAX(position) AS position,
                SUM(rushing_yards) AS rushing_yards,
                SUM(rushing_tds) AS rushing_tds,
                COUNT(DISTINCT game_id) AS games
            FROM player_game_stats
            WHERE season = %s
            AND season_type = 'REG'
            GROUP BY player_id, player_name, player_display_name
            ORDER BY rushing_yards DESC
            LIMIT %s
            """,
            (season, limit),
        )

        results = cursor.fetchall()

        return [
            {
                "player": row[0],
                "position": row[1],
                "rushing_yards": int(row[2] or 0),
                "rushing_tds": int(row[3] or 0),
                "games": row[4],
            }
            for row in results
        ]

    finally:
        connection.close()


def get_passing_leaders(season: int, limit: int = 10):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COALESCE(player_display_name, player_name) AS player,
                MAX(position) AS position,
                SUM(passing_yards) AS passing_yards,
                SUM(passing_tds) AS passing_tds,
                SUM(interceptions) AS interceptions,
                COUNT(DISTINCT game_id) AS games
            FROM player_game_stats
            WHERE season = %s
            AND season_type = 'REG'
            GROUP BY player_id, player_name, player_display_name
            HAVING SUM(COALESCE(passing_yards, 0)) > 0
            ORDER BY passing_yards DESC
            LIMIT %s
            """,
            (season, limit),
        )

        results = cursor.fetchall()

        return [
            {
                "player": row[0],
                "position": row[1],
                "passing_yards": int(row[2] or 0),
                "passing_tds": int(row[3] or 0),
                "interceptions": int(row[4] or 0),
                "games": row[5],
            }
            for row in results
        ]

    finally:
        connection.close()


def get_receiving_leaders(season: int, limit: int = 10):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COALESCE(player_display_name, player_name) AS player,
                MAX(position) AS position,
                SUM(receiving_yards) AS receiving_yards,
                SUM(receiving_tds) AS receiving_tds,
                SUM(receptions) AS receptions,
                SUM(targets) AS targets,
                COUNT(DISTINCT game_id) AS games
            FROM player_game_stats
            WHERE season = %s
            AND season_type = 'REG'
            GROUP BY player_id, player_name, player_display_name
            HAVING SUM(COALESCE(receiving_yards, 0)) > 0
            ORDER BY receiving_yards DESC
            LIMIT %s
            """,
            (season, limit),
        )

        results = cursor.fetchall()

        return [
            {
                "player": row[0],
                "position": row[1],
                "receiving_yards": int(row[2] or 0),
                "receiving_tds": int(row[3] or 0),
                "receptions": int(row[4] or 0),
                "targets": int(row[5] or 0),
                "games": row[6],
            }
            for row in results
        ]

    finally:
        connection.close()


def get_stat_leaders(
    category: str, season: int, limit: int = 10, statistic: str = "yards"
):
    # Only allow predefined categories and database columns.
    configurations = {
        "rushing": {"yards": "rushing_yards", "touchdowns": "rushing_tds"},
        "passing": {
            "yards": "passing_yards",
            "touchdowns": "passing_tds",
            "interceptions": "interceptions",
        },
        "receiving": {
            "yards": "receiving_yards",
            "touchdowns": "receiving_tds",
            "receptions": "receptions",
        },
    }

    if category not in configurations:
        raise ValueError("Unsupported statistics category.")

    if statistic not in configurations[category]:
        raise ValueError("Unsupported statistic for this category.")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    sort_column = configurations[category][statistic]

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if category == "rushing":
            metric_columns = ["rushing_yards", "rushing_tds"]
        elif category == "passing":
            metric_columns = ["passing_yards", "passing_tds", "interceptions"]
        else:
            metric_columns = [
                "receiving_yards",
                "receiving_tds",
                "receptions",
                "targets",
            ]

        select_columns = [
            "COALESCE(player_display_name, player_name) AS player",
            "MAX(position) AS position",
        ]

        select_columns += [
            f"SUM(COALESCE({column}, 0)) AS {column}" for column in metric_columns
        ]

        select_columns.append("COUNT(DISTINCT game_id) AS games")

        query = f"""
            SELECT {", ".join(select_columns)}
            FROM player_game_stats
            WHERE season = %s
            AND season_type = 'REG'
            GROUP BY player_id, player_name, player_display_name
            ORDER BY SUM(COALESCE({sort_column}, 0)) DESC
            LIMIT %s
        """

        cursor.execute(query, (season, limit))

        results = cursor.fetchall()

        column_names = [description[0] for description in cursor.description]

        formatted_results = []

        for row in results:
            player = dict(zip(column_names, row))

            for column in metric_columns:
                player[column] = int(player[column] or 0)

            formatted_results.append(player)

        return formatted_results

    finally:
        connection.close()


def get_player_stats(player: str, season: int):
    if not player or not player.strip():
        raise ValueError("Please provide a player name.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                player_id,
                COALESCE(player_display_name, player_name) AS player,
                MAX(position) AS position,

                SUM(COALESCE(rushing_yards, 0)) AS rushing_yards,
                SUM(COALESCE(rushing_tds, 0)) AS rushing_tds,
                SUM(COALESCE(passing_yards, 0)) AS passing_yards,
                SUM(COALESCE(passing_tds, 0)) AS passing_tds,
                SUM(COALESCE(interceptions, 0)) AS interceptions,
                SUM(COALESCE(receiving_yards, 0)) AS receiving_yards,
                SUM(COALESCE(receiving_tds, 0)) AS receiving_tds,
                SUM(COALESCE(receptions, 0)) AS receptions,

                COUNT(DISTINCT game_id) AS games,

                COUNT(DISTINCT CASE
                    WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN game_id
                END) AS home_games,

                COUNT(DISTINCT CASE
                    WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN game_id
                END) AS away_games,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(passing_yards, 0) ELSE 0 END) AS home_passing_yards,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(passing_tds, 0) ELSE 0 END) AS home_passing_tds,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(interceptions, 0) ELSE 0 END) AS home_interceptions,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(passing_yards, 0) ELSE 0 END) AS away_passing_yards,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(passing_tds, 0) ELSE 0 END) AS away_passing_tds,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(interceptions, 0) ELSE 0 END) AS away_interceptions,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(rushing_yards, 0) ELSE 0 END) AS home_rushing_yards,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(rushing_tds, 0) ELSE 0 END) AS home_rushing_tds,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(rushing_yards, 0) ELSE 0 END) AS away_rushing_yards,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(rushing_tds, 0) ELSE 0 END) AS away_rushing_tds,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(receiving_yards, 0) ELSE 0 END) AS home_receiving_yards,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(receiving_tds, 0) ELSE 0 END) AS home_receiving_tds,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN COALESCE(receptions, 0) ELSE 0 END) AS home_receptions,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(receiving_yards, 0) ELSE 0 END) AS away_receiving_yards,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(receiving_tds, 0) ELSE 0 END) AS away_receiving_tds,

                SUM(CASE WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN COALESCE(receptions, 0) ELSE 0 END) AS away_receptions

            FROM player_game_stats
            WHERE season = %s
              AND season_type = 'REG'
              AND (
                  player_name ILIKE %s
                  OR player_display_name ILIKE %s
              )
            GROUP BY player_id, player_name, player_display_name
            """,
            (season, f"%{player.strip()}%", f"%{player.strip()}%"),
        )

        results = cursor.fetchall()

        if not results:
            raise ValueError(f"No statistics found for {player} in {season}.")

        columns = [description[0] for description in cursor.description]
        player_results = []

        for row in results:
            player_id = row[0]

            cursor.execute(
                """
SELECT
    -- Overall record
    COUNT(*) FILTER (
        WHERE
            (p.recent_team = g.home_team AND g.home_score > g.away_score)
            OR
            (p.recent_team = g.away_team AND g.away_score > g.home_score)
    ) AS wins,

    COUNT(*) FILTER (
        WHERE
            (p.recent_team = g.home_team AND g.home_score < g.away_score)
            OR
            (p.recent_team = g.away_team AND g.away_score < g.home_score)
    ) AS losses,

    COUNT(*) FILTER (
        WHERE g.home_score = g.away_score
          AND p.recent_team IN (g.home_team, g.away_team)
    ) AS ties,

    -- Points
    SUM(
        CASE
            WHEN p.recent_team = g.home_team THEN g.home_score
            ELSE g.away_score
        END
    ) AS points_for,

    SUM(
        CASE
            WHEN p.recent_team = g.home_team THEN g.away_score
            ELSE g.home_score
        END
    ) AS points_against,

    -- Home record
    COUNT(*) FILTER (
        WHERE p.recent_team = g.home_team
          AND g.home_score > g.away_score
    ) AS home_wins,

    COUNT(*) FILTER (
        WHERE p.recent_team = g.home_team
          AND g.home_score < g.away_score
    ) AS home_losses,

    COUNT(*) FILTER (
        WHERE p.recent_team = g.home_team
          AND g.home_score = g.away_score
    ) AS home_ties,

    -- Away record
    COUNT(*) FILTER (
        WHERE p.recent_team = g.away_team
          AND g.away_score > g.home_score
    ) AS away_wins,

    COUNT(*) FILTER (
        WHERE p.recent_team = g.away_team
          AND g.away_score < g.home_score
    ) AS away_losses,

    COUNT(*) FILTER (
        WHERE p.recent_team = g.away_team
          AND g.away_score = g.home_score
    ) AS away_ties,

    -- Teams played for
    ARRAY_AGG(DISTINCT p.recent_team ORDER BY p.recent_team)
        AS teams_played_for

FROM (
    SELECT DISTINCT game_id, recent_team
    FROM player_game_stats
    WHERE player_id = %s
      AND season = %s
      AND season_type = 'REG'
) p

JOIN games g ON g.game_id = p.game_id

WHERE g.game_type = 'REG'
  AND g.home_score IS NOT NULL
  AND g.away_score IS NOT NULL
  AND p.recent_team IN (g.home_team, g.away_team)
""",
                (player_id, season),
            )

            record = cursor.fetchone()

            player_results.append((row, record))

        return [
            {
                **{
                    column: (
                        int(value or 0)
                        if column not in ("player_id", "player", "position")
                        else value
                    )
                    for column, value in zip(columns, row)
                },
                "wins": int(record[0] or 0),
                "losses": int(record[1] or 0),
                "ties": int(record[2] or 0),
                "points_for": int(record[3] or 0),
                "points_against": int(record[4] or 0),
                "home_wins": int(record[5] or 0),
                "home_losses": int(record[6] or 0),
                "home_ties": int(record[7] or 0),
                "away_wins": int(record[8] or 0),
                "away_losses": int(record[9] or 0),
                "away_ties": int(record[10] or 0),
                "teams_played_for": record[11] or [],
            }
            for row, record in player_results
        ]

    finally:
        connection.close()


def compare_players(player1: str, player2: str, season: int):
    if not player1 or not player2:
        raise ValueError("Two player names are required.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        def fetch_player(name):
            cursor.execute(
                """
                SELECT
                    COALESCE(player_display_name, player_name) AS player,
                    MAX(position) AS position,
                    SUM(COALESCE(passing_yards, 0)) AS passing_yards,
                    SUM(COALESCE(passing_tds, 0)) AS passing_tds,
                    SUM(COALESCE(interceptions, 0)) AS interceptions,
                    SUM(COALESCE(rushing_yards, 0)) AS rushing_yards,
                    SUM(COALESCE(rushing_tds, 0)) AS rushing_tds,
                    SUM(COALESCE(receiving_yards, 0)) AS receiving_yards,
                    SUM(COALESCE(receiving_tds, 0)) AS receiving_tds,
                    SUM(COALESCE(receptions, 0)) AS receptions,
                    COUNT(DISTINCT game_id) AS games
                FROM player_game_stats
                WHERE season = %s
                  AND season_type = 'REG'
                  AND (
                      player_name ILIKE %s
                      OR player_display_name ILIKE %s
                  )
                GROUP BY player_id, player_name, player_display_name
                """,
                (season, name, name),
            )

            rows = cursor.fetchall()

            if not rows:
                raise ValueError(f"No statistics found for {name} in {season}.")

            if len(rows) > 1:
                raise ValueError(
                    f"Multiple players matched '{name}'. Please use a more specific name."
                )

            columns = [description[0] for description in cursor.description]
            result = dict(zip(columns, rows[0]))

            for key in (
                "passing_yards",
                "passing_tds",
                "interceptions",
                "rushing_yards",
                "rushing_tds",
                "receiving_yards",
                "receiving_tds",
                "receptions",
                "games",
            ):
                result[key] = int(result[key] or 0)

            return result

        first_player = fetch_player(player1)
        second_player = fetch_player(player2)

        return {"player1": first_player, "player2": second_player, "season": season}

    finally:
        connection.close()


def get_player_vs_team(player: str, team: str, season: int):
    if not player or not player.strip():
        raise ValueError("Please provide a player name.")

    if not team or not team.strip():
        raise ValueError("Please provide an opponent team.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COALESCE(player_display_name, player_name) AS player,
                MAX(position) AS position,
                opponent_team,
                COUNT(DISTINCT game_id) AS games,

                SUM(COALESCE(passing_yards, 0)) AS passing_yards,
                SUM(COALESCE(passing_tds, 0)) AS passing_tds,
                SUM(COALESCE(interceptions, 0)) AS interceptions,
                SUM(COALESCE(rushing_yards, 0)) AS rushing_yards,
                SUM(COALESCE(rushing_tds, 0)) AS rushing_tds,
                SUM(COALESCE(receiving_yards, 0)) AS receiving_yards,
                SUM(COALESCE(receiving_tds, 0)) AS receiving_tds,
                SUM(COALESCE(receptions, 0)) AS receptions

            FROM player_game_stats
            WHERE season = %s
              AND season_type = 'REG'
              AND (
                  player_name ILIKE %s
                  OR player_display_name ILIKE %s
              )
              AND opponent_team = %s
            GROUP BY player_id, player_name, player_display_name, opponent_team
            """,
            (
                season,
                f"%{player.strip()}%",
                f"%{player.strip()}%",
                team.strip().upper(),
            ),
        )

        rows = cursor.fetchall()

        if not rows:
            raise ValueError(
                f"No statistics found for {player} against {team} in {season}."
            )

        if len(rows) > 1:
            raise ValueError(
                f"Multiple players matched '{player}'. Please use a more specific name."
            )

        columns = [description[0] for description in cursor.description]
        result = dict(zip(columns, rows[0]))

        for key in (
            "games",
            "passing_yards",
            "passing_tds",
            "interceptions",
            "rushing_yards",
            "rushing_tds",
            "receiving_yards",
            "receiving_tds",
            "receptions",
        ):
            result[key] = int(result[key] or 0)

        # Fetch individual games.
        cursor.execute(
            """
            SELECT
                game_id,
                week,
                recent_team AS player_team,
                opponent_team,

                CASE
                    WHEN recent_team = SPLIT_PART(game_id, '_', 4)
                    THEN 'Home'
                    WHEN recent_team = SPLIT_PART(game_id, '_', 3)
                    THEN 'Away'
                    ELSE 'Unknown'
                END AS home_away,

                COALESCE(passing_yards, 0) AS passing_yards,
                COALESCE(passing_tds, 0) AS passing_tds,
                COALESCE(interceptions, 0) AS interceptions,
                COALESCE(rushing_yards, 0) AS rushing_yards,
                COALESCE(rushing_tds, 0) AS rushing_tds,
                COALESCE(receiving_yards, 0) AS receiving_yards,
                COALESCE(receiving_tds, 0) AS receiving_tds,
                COALESCE(receptions, 0) AS receptions

            FROM player_game_stats
            WHERE season = %s
              AND season_type = 'REG'
              AND (
                  player_name ILIKE %s
                  OR player_display_name ILIKE %s
              )
              AND opponent_team = %s
            ORDER BY week
            """,
            (
                season,
                f"%{player.strip()}%",
                f"%{player.strip()}%",
                team.strip().upper(),
            ),
        )

        game_rows = cursor.fetchall()
        game_columns = [description[0] for description in cursor.description]

        result["game_log"] = []

        for row in game_rows:
            game = dict(zip(game_columns, row))

            for key in (
                "week",
                "passing_yards",
                "passing_tds",
                "interceptions",
                "rushing_yards",
                "rushing_tds",
                "receiving_yards",
                "receiving_tds",
                "receptions",
            ):
                game[key] = int(game[key] or 0)

            result["game_log"].append(game)

        return result

    finally:
        connection.close()


def get_head_to_head_stats(player1: str, player2: str, season: int):
    if not player1 or not player2:
        raise ValueError("Two player names are required.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                p1.game_id,
                p1.week,

                COALESCE(p1.player_display_name, p1.player_name)
                    AS player1,
                p1.position AS player1_position,
                p1.recent_team AS player1_team,

                COALESCE(p2.player_display_name, p2.player_name)
                    AS player2,
                p2.position AS player2_position,
                p2.recent_team AS player2_team,

                CASE
                    WHEN p1.recent_team = SPLIT_PART(p1.game_id, '_', 4)
                    THEN 'Home'
                    WHEN p1.recent_team = SPLIT_PART(p1.game_id, '_', 3)
                    THEN 'Away'
                    ELSE 'Unknown'
                END AS player1_location,

                CASE
                    WHEN p2.recent_team = SPLIT_PART(p2.game_id, '_', 4)
                    THEN 'Home'
                    WHEN p2.recent_team = SPLIT_PART(p2.game_id, '_', 3)
                    THEN 'Away'
                    ELSE 'Unknown'
                END AS player2_location,

                COALESCE(p1.passing_yards, 0) AS player1_passing_yards,
                COALESCE(p1.passing_tds, 0) AS player1_passing_tds,
                COALESCE(p1.interceptions, 0) AS player1_interceptions,
                COALESCE(p1.rushing_yards, 0) AS player1_rushing_yards,
                COALESCE(p1.rushing_tds, 0) AS player1_rushing_tds,
                COALESCE(p1.receiving_yards, 0) AS player1_receiving_yards,
                COALESCE(p1.receiving_tds, 0) AS player1_receiving_tds,
                COALESCE(p1.receptions, 0) AS player1_receptions,

                COALESCE(p2.passing_yards, 0) AS player2_passing_yards,
                COALESCE(p2.passing_tds, 0) AS player2_passing_tds,
                COALESCE(p2.interceptions, 0) AS player2_interceptions,
                COALESCE(p2.rushing_yards, 0) AS player2_rushing_yards,
                COALESCE(p2.rushing_tds, 0) AS player2_rushing_tds,
                COALESCE(p2.receiving_yards, 0) AS player2_receiving_yards,
                COALESCE(p2.receiving_tds, 0) AS player2_receiving_tds,
                COALESCE(p2.receptions, 0) AS player2_receptions

            FROM player_game_stats p1
            JOIN player_game_stats p2
                ON p1.game_id = p2.game_id
                AND p1.season = p2.season

            WHERE p1.season = %s
              AND p1.season_type = 'REG'
              AND p2.season_type = 'REG'

              AND (
                  p1.player_name ILIKE %s
                  OR p1.player_display_name ILIKE %s
              )

              AND (
                  p2.player_name ILIKE %s
                  OR p2.player_display_name ILIKE %s
              )

            ORDER BY p1.week
            """,
            (
                season,
                f"%{player1.strip()}%",
                f"%{player1.strip()}%",
                f"%{player2.strip()}%",
                f"%{player2.strip()}%",
            ),
        )

        rows = cursor.fetchall()

        if not rows:
            raise ValueError(
                f"No games found where {player1} and {player2} "
                f"both appeared in {season}."
            )

        columns = [description[0] for description in cursor.description]

        game_log = [dict(zip(columns, row)) for row in rows]

        return {
            "player1": game_log[0]["player1"],
            "player2": game_log[0]["player2"],
            "season": season,
            "games": len(game_log),
            "game_log": game_log,
        }

    finally:
        connection.close()


def get_team_vs_team(team1: str, team2: str, season: int):
    if not team1 or not team2:
        raise ValueError("Two team abbreviations are required.")

    team1 = team1.strip().upper()
    team2 = team2.strip().upper()

    if team1 == team2:
        raise ValueError("Please provide two different teams.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                game_id,
                game_date,
                week,
                game_type,
                home_team,
                away_team,
                home_score,
                away_score,

                CASE
                    WHEN home_score > away_score THEN home_team
                    WHEN away_score > home_score THEN away_team
                    ELSE 'TIE'
                END AS winner

            FROM games

            WHERE season = %s
              AND game_type IN ('REG', 'WC', 'DIV', 'CON', 'SB')
              AND (
                  (home_team = %s AND away_team = %s)
                  OR
                  (home_team = %s AND away_team = %s)
              )
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL

            ORDER BY game_date
            """,
            (season, team1, team2, team2, team1),
        )

        rows = cursor.fetchall()

        if not rows:
            raise ValueError(f"No games found between {team1} and {team2} in {season}.")

        columns = [description[0] for description in cursor.description]

        game_log = [dict(zip(columns, row)) for row in rows]

        team1_wins = sum(1 for game in game_log if game["winner"] == team1)

        team2_wins = sum(1 for game in game_log if game["winner"] == team2)

        ties = sum(1 for game in game_log if game["winner"] == "TIE")

        return {
            "team1": team1,
            "team2": team2,
            "season": season,
            "team1_wins": team1_wins,
            "team2_wins": team2_wins,
            "ties": ties,
            "games": len(game_log),
            "game_log": game_log,
        }

    finally:
        connection.close()


def get_player_game_log(player: str, season: int):
    if not player or not player.strip():
        raise ValueError("Please provide a player name.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Identify the player.
        cursor.execute(
            """
            SELECT
                player_id,
                COALESCE(MAX(player_display_name), MAX(player_name)) AS player,
                MAX(position) AS position
            FROM player_game_stats
            WHERE season = %s
              AND season_type IN ('REG', 'POST')
              AND (
                  player_name ILIKE %s
                  OR player_display_name ILIKE %s
              )
            GROUP BY player_id
            """,
            (season, f"%{player.strip()}%", f"%{player.strip()}%"),
        )

        players = cursor.fetchall()

        if not players:
            raise ValueError(f"No game logs found for {player} in {season}.")

        if len(players) > 1:
            raise ValueError(
                f"Multiple players matched '{player}'. "
                "Please use a more specific name."
            )

        player_id, player_name, position = players[0]

        # Fetch every regular-season and postseason game.
        cursor.execute(
            """
            SELECT
                p.game_id,
                g.game_date,
                p.week,
                g.game_type,

                p.recent_team AS player_team,

                CASE
                    WHEN p.recent_team = g.home_team
                    THEN g.away_team
                    ELSE g.home_team
                END AS opponent_team,

                CASE
                    WHEN p.recent_team = g.home_team
                    THEN 'Home'
                    ELSE 'Away'
                END AS home_away,

                g.home_score,
                g.away_score,

                CASE
                    WHEN g.home_score = g.away_score THEN 'TIE'
                    WHEN p.recent_team = g.home_team
                         AND g.home_score > g.away_score THEN 'W'
                    WHEN p.recent_team = g.away_team
                         AND g.away_score > g.home_score THEN 'W'
                    ELSE 'L'
                END AS result,

                CASE
                    WHEN p.recent_team = g.home_team
                    THEN g.home_score
                    ELSE g.away_score
                END AS team_score,

                CASE
                    WHEN p.recent_team = g.home_team
                    THEN g.away_score
                    ELSE g.home_score
                END AS opponent_score,

                COALESCE(p.passing_yards, 0) AS passing_yards,
                COALESCE(p.passing_tds, 0) AS passing_tds,
                COALESCE(p.interceptions, 0) AS interceptions,
                COALESCE(p.rushing_yards, 0) AS rushing_yards,
                COALESCE(p.rushing_tds, 0) AS rushing_tds,
                COALESCE(p.receiving_yards, 0) AS receiving_yards,
                COALESCE(p.receiving_tds, 0) AS receiving_tds,
                COALESCE(p.receptions, 0) AS receptions,
                COALESCE(p.targets, 0) AS targets

            FROM player_game_stats p
            JOIN games g ON g.game_id = p.game_id

            WHERE p.player_id = %s
              AND p.season = %s
              AND p.season_type IN ('REG', 'POST')
              AND g.game_type IN ('REG', 'WC', 'DIV', 'CON', 'SB')
              AND g.home_score IS NOT NULL
              AND g.away_score IS NOT NULL
              AND p.recent_team IN (g.home_team, g.away_team)

            ORDER BY g.game_date, p.week
            """,
            (player_id, season),
        )

        rows = cursor.fetchall()

        columns = [description[0] for description in cursor.description]

        game_log = []

        for row in rows:
            game = dict(zip(columns, row))

            for key in (
                "week",
                "home_score",
                "away_score",
                "team_score",
                "opponent_score",
                "passing_yards",
                "passing_tds",
                "interceptions",
                "rushing_yards",
                "rushing_tds",
                "receiving_yards",
                "receiving_tds",
                "receptions",
                "targets",
            ):
                game[key] = int(game[key] or 0)

            game_log.append(game)

        return {
            "player": player_name,
            "player_id": player_id,
            "position": position,
            "season": season,
            "games": len(game_log),
            "game_log": game_log,
        }

    finally:
        connection.close()


def get_team_season_records(season: int, game_type: str = "REG"):
    if game_type not in ("REG", "POST"):
        raise ValueError("Game type must be REG or POST.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if game_type == "REG":
            game_types = ("REG",)
        else:
            game_types = ("WC", "DIV", "CON", "SB")

        cursor.execute(
            """
            WITH team_games AS (
                SELECT
                    home_team AS team,
                    'Home' AS location,
                    home_score AS points_for,
                    away_score AS points_against
                FROM games
                WHERE season = %s
                  AND game_type = ANY(%s)
                  AND home_score IS NOT NULL
                  AND away_score IS NOT NULL

                UNION ALL

                SELECT
                    away_team AS team,
                    'Away' AS location,
                    away_score AS points_for,
                    home_score AS points_against
                FROM games
                WHERE season = %s
                  AND game_type = ANY(%s)
                  AND home_score IS NOT NULL
                  AND away_score IS NOT NULL
            ),

            team_results AS (
                SELECT
                    team,
                    location,
                    points_for,
                    points_against,
                    CASE
                        WHEN points_for > points_against THEN 'W'
                        WHEN points_for < points_against THEN 'L'
                        ELSE 'T'
                    END AS result
                FROM team_games
            )

            SELECT
                team,
                COUNT(*) AS games,
                COUNT(*) FILTER (WHERE result = 'W') AS wins,
                COUNT(*) FILTER (WHERE result = 'L') AS losses,
                COUNT(*) FILTER (WHERE result = 'T') AS ties,

                SUM(points_for) AS points_for,
                SUM(points_against) AS points_against,
                SUM(points_for - points_against) AS point_differential,

                COUNT(*) FILTER (
                    WHERE location = 'Home' AND result = 'W'
                ) AS home_wins,

                COUNT(*) FILTER (
                    WHERE location = 'Home' AND result = 'L'
                ) AS home_losses,

                COUNT(*) FILTER (
                    WHERE location = 'Home' AND result = 'T'
                ) AS home_ties,

                COUNT(*) FILTER (
                    WHERE location = 'Away' AND result = 'W'
                ) AS away_wins,

                COUNT(*) FILTER (
                    WHERE location = 'Away' AND result = 'L'
                ) AS away_losses,

                COUNT(*) FILTER (
                    WHERE location = 'Away' AND result = 'T'
                ) AS away_ties

            FROM team_results
            GROUP BY team
            ORDER BY
                wins DESC,
                losses ASC,
                point_differential DESC,
                points_for DESC
            """,
            (season, list(game_types), season, list(game_types)),
        )

        rows = cursor.fetchall()

        columns = [description[0] for description in cursor.description]

        records = []

        for row in rows:
            record = dict(zip(columns, row))

            for key, value in record.items():
                if key != "team" and value is not None:
                    record[key] = int(value)

            records.append(record)

        return {
            "season": season,
            "game_type": game_type,
            "teams": len(records),
            "records": records,
        }

    finally:
        connection.close()
