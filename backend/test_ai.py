from app.services.stats_service import get_stat_leaders

tests = [
    ("rushing", 2023, "yards"),
    ("rushing", 2023, "touchdowns"),
    ("passing", 2023, "touchdowns"),
    ("receiving", 2023, "receptions"),
]

for category, season, statistic in tests:
    print(f"\n{category.upper()} - {statistic.upper()}")

    results = get_stat_leaders(
        category=category, season=season, limit=5, statistic=statistic
    )

    for index, player in enumerate(results, 1):
        print(index, player)
