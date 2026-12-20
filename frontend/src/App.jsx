import { useState } from "react";

const suggestions = [
  "Who had the most rushing yards in 2023?",
  "Who threw the most passing touchdowns in 2024?",
  "How did Patrick Mahomes perform against Buffalo?",
  "Compare Josh Allen and Lamar Jackson",
];

const categories = {
  rushing: {
    label: "Rushing",
    title: "Rushing Leaders",
    endpoint: "rushing",
    columns: [
      { label: "Yards", key: "rushing_yards" },
      { label: "TDs", key: "rushing_tds" },
      { label: "Games", key: "games" },
    ],
  },
  passing: {
    label: "Passing",
    title: "Passing Leaders",
    endpoint: "passing",
    columns: [
      { label: "Yards", key: "passing_yards" },
      { label: "TDs", key: "passing_tds" },
      { label: "INTs", key: "interceptions" },
      { label: "Games", key: "games" },
    ],
  },
  receiving: {
    label: "Receiving",
    title: "Receiving Leaders",
    endpoint: "receiving",
    columns: [
      { label: "Yards", key: "receiving_yards" },
      { label: "TDs", key: "receiving_tds" },
      { label: "Receptions", key: "receptions" },
      { label: "Targets", key: "targets" },
      { label: "Games", key: "games" },
    ],
  },
};
const playerStatGroups = [
  {
    title: "Passing",
    stats: [
      { label: "Passing Yards", key: "passing_yards" },
      { label: "Passing TDs", key: "passing_tds" },
      { label: "Interceptions", key: "interceptions" },
    ],
  },
  {
    title: "Rushing",
    stats: [
      { label: "Rushing Yards", key: "rushing_yards" },
      { label: "Rushing TDs", key: "rushing_tds" },
    ],
  },
  {
    title: "Receiving",
    stats: [
      { label: "Receiving Yards", key: "receiving_yards" },
      { label: "Receiving TDs", key: "receiving_tds" },
      { label: "Receptions", key: "receptions" },
    ],
  },
];
function PlayerComparison({ results, season }) {
  const { player1, player2 } = results;

  const statGroups = [
    {
      title: "Passing",
      stats: [
        { label: "Passing Yards", key: "passing_yards" },
        { label: "Passing TDs", key: "passing_tds" },
        { label: "Interceptions", key: "interceptions", lowerIsBetter: true },
      ],
    },
    {
      title: "Rushing",
      stats: [
        { label: "Rushing Yards", key: "rushing_yards" },
        { label: "Rushing TDs", key: "rushing_tds" },
      ],
    },
    {
      title: "Receiving",
      stats: [
        { label: "Receiving Yards", key: "receiving_yards" },
        { label: "Receiving TDs", key: "receiving_tds" },
        { label: "Receptions", key: "receptions" },
      ],
    },
    {
      title: "Games",
      stats: [{ label: "Games Played", key: "games" }],
    },
  ];

  return (
    <>
      <div className="border-b border-white/10 p-6">
        <p className="text-xs font-semibold tracking-widest text-blue-400">
          HEAD-TO-HEAD COMPARISON
        </p>
        <h3 className="mt-2 text-2xl font-bold">
          {player1.player} vs. {player2.player}
        </h3>
        <p className="mt-1 text-sm text-gray-400">{season} Regular Season</p>
      </div>

      <div className="grid gap-4 p-6 sm:grid-cols-2">
        {[player1, player2].map((player, index) => (
          <div
            key={player.player}
            className="rounded-xl border border-white/10 bg-[#0b1120] p-6"
          >
            <p className="text-xs font-semibold tracking-widest text-blue-400">
              {index === 0 ? "PLAYER 1" : "PLAYER 2"}
            </p>

            <h4 className="mt-2 text-2xl font-bold">{player.player}</h4>

            <p className="mt-1 text-sm text-gray-400">{player.position}</p>
          </div>
        ))}
      </div>

      <div className="px-6 pb-6">
        {statGroups.map((group) => (
          <div key={group.title} className="mb-6">
            <h4 className="mb-3 text-sm font-semibold tracking-wider text-blue-400">
              {group.title.toUpperCase()}
            </h4>

            <div className="overflow-hidden rounded-xl border border-white/10">
              {group.stats.map((stat) => {
                const value1 = player1[stat.key] ?? 0;
                const value2 = player2[stat.key] ?? 0;

                const player1Leads = stat.lowerIsBetter
                  ? value1 < value2
                  : value1 > value2;

                const player2Leads = stat.lowerIsBetter
                  ? value2 < value1
                  : value2 > value1;

                return (
                  <div
                    key={stat.key}
                    className="grid grid-cols-[1fr_auto_1fr] items-center border-b border-white/5 px-4 py-4 last:border-b-0"
                  >
                    <p
                      className={`text-lg font-bold ${
                        player1Leads ? "text-blue-400" : "text-gray-300"
                      }`}
                    >
                      {Number(value1).toLocaleString()}
                    </p>

                    <p className="px-2 text-center text-xs text-gray-500">
                      {stat.label}
                    </p>

                    <p
                      className={`text-right text-lg font-bold ${
                        player2Leads ? "text-blue-400" : "text-gray-300"
                      }`}
                    >
                      {Number(value2).toLocaleString()}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

function PlayerVsTeam({ results, season }) {
  const statGroups = [
    {
      title: "Passing",
      stats: [
        { label: "Passing Yards", key: "passing_yards" },
        { label: "Passing TDs", key: "passing_tds" },
        { label: "Interceptions", key: "interceptions" },
      ],
    },
    {
      title: "Rushing",
      stats: [
        { label: "Rushing Yards", key: "rushing_yards" },
        { label: "Rushing TDs", key: "rushing_tds" },
      ],
    },
    {
      title: "Receiving",
      stats: [
        { label: "Receiving Yards", key: "receiving_yards" },
        { label: "Receiving TDs", key: "receiving_tds" },
        { label: "Receptions", key: "receptions" },
      ],
    },
  ];

  const gameLog = results.game_log || [];

  return (
    <>
      <div className="border-b border-white/10 p-6">
        <p className="text-xs font-semibold tracking-widest text-blue-400">
          PLAYER MATCHUP ANALYSIS
        </p>

        <h3 className="mt-2 text-2xl font-bold">
          {results.player} vs. {results.opponent_team}
        </h3>

        <p className="mt-1 text-sm text-gray-400">
          {results.position} · {season} Regular Season
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 p-6">
        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-500">OPPONENT</p>
          <p className="mt-2 text-2xl font-bold">{results.opponent_team}</p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-500">GAMES PLAYED</p>
          <p className="mt-2 text-2xl font-bold text-blue-400">
            {results.games}
          </p>
        </div>
      </div>

      {results.games > 0 ? (
        <>
          <div className="grid gap-4 p-6 pt-0 sm:grid-cols-2">
            {statGroups.map((group) => (
              <div
                key={group.title}
                className="rounded-xl border border-white/10 bg-[#0b1120] p-5"
              >
                <h4 className="mb-4 text-sm font-semibold text-blue-400">
                  {group.title}
                </h4>

                <div className="space-y-4">
                  {group.stats.map((stat) => (
                    <div key={stat.key}>
                      <p className="text-xs text-gray-500">{stat.label}</p>

                      <p className="mt-1 text-2xl font-bold">
                        {Number(results[stat.key] ?? 0).toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* Individual game breakdown */}
          <div className="border-t border-white/10 p-6">
            <div className="mb-5">
              <p className="text-xs font-semibold tracking-widest text-blue-400">
                GAME-BY-GAME BREAKDOWN
              </p>
              <h4 className="mt-2 text-xl font-bold">Matchup History</h4>
              <p className="mt-1 text-sm text-gray-400">
                Individual performances against {results.opponent_team}
              </p>
            </div>

            <div className="overflow-x-auto rounded-xl border border-white/10">
              <table className="w-full text-left text-sm">
                <thead className="bg-white/5 text-xs uppercase tracking-wider text-gray-500">
                  <tr>
                    <th className="px-4 py-4">Week</th>
                    <th className="px-4 py-4">Player's Team</th>
                    <th className="px-4 py-4">Opponent</th>
                    <th className="px-4 py-4">Location</th>
                    <th className="px-4 py-4 text-right">Pass Yds</th>
                    <th className="px-4 py-4 text-right">Pass TD</th>
                    <th className="px-4 py-4 text-right">INT</th>
                    <th className="px-4 py-4 text-right">Rush Yds</th>
                    <th className="px-4 py-4 text-right">Rush TD</th>
                  </tr>
                </thead>

                <tbody>
                  {gameLog.map((game) => (
                    <tr
                      key={game.game_id}
                      className="border-t border-white/5 transition hover:bg-white/5"
                    >
                      <td className="px-4 py-4 font-medium">{game.week}</td>

                      <td className="px-4 py-4 font-semibold text-blue-400">
                        {game.player_team}
                      </td>

                      <td className="px-4 py-4">{game.opponent_team}</td>

                      <td className="px-4 py-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold ${
                            game.home_away === "Home"
                              ? "bg-green-500/10 text-green-400"
                              : game.home_away === "Away"
                                ? "bg-orange-500/10 text-orange-400"
                                : "bg-gray-500/10 text-gray-400"
                          }`}
                        >
                          {game.home_away}
                        </span>
                      </td>

                      <td className="px-4 py-4 text-right">
                        {game.passing_yards.toLocaleString()}
                      </td>

                      <td className="px-4 py-4 text-right">
                        {game.passing_tds}
                      </td>

                      <td className="px-4 py-4 text-right">
                        {game.interceptions}
                      </td>

                      <td className="px-4 py-4 text-right">
                        {game.rushing_yards.toLocaleString()}
                      </td>

                      <td className="px-4 py-4 text-right">
                        {game.rushing_tds}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {gameLog.length === 0 && (
              <p className="mt-4 text-center text-sm text-gray-400">
                No individual game records available.
              </p>
            )}
          </div>
        </>
      ) : (
        <p className="px-6 pb-6 text-center text-gray-400">
          No games found against this opponent in {season}.
        </p>
      )}
    </>
  );
}

function PlayerGameLog({ results, season }) {
  const gameLog = results.game_log || [];

  return (
    <>
      <div className="border-b border-white/10 p-6">
        <p className="text-xs font-semibold tracking-widest text-blue-400">
          PLAYER SEASON GAME LOG
        </p>

        <h3 className="mt-2 text-2xl font-bold">{results.player}</h3>

        <p className="mt-1 text-sm text-gray-400">
          {results.position} · {season} Regular Season and Postseason
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 p-6 sm:grid-cols-3">
        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-400">GAMES PLAYED</p>
          <p className="mt-2 text-3xl font-bold text-blue-400">
            {results.games}
          </p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-400">PLAYER ID</p>
          <p className="mt-2 text-lg font-bold">{results.player_id}</p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-400">POSITION</p>
          <p className="mt-2 text-3xl font-bold">{results.position}</p>
        </div>
      </div>

      <div className="border-t border-white/10 p-6">
        <div className="mb-5">
          <p className="text-xs font-semibold tracking-widest text-blue-400">
            GAME-BY-GAME BREAKDOWN
          </p>

          <h4 className="mt-2 text-xl font-bold">{season} Game Log</h4>

          <p className="mt-1 text-sm text-gray-400">
            Individual performance, team results, and final scores
          </p>
        </div>

        <div className="overflow-x-auto rounded-xl border border-white/10">
          <table className="w-full text-left text-sm">
            <thead className="bg-white/5 text-xs uppercase tracking-wider text-gray-500">
              <tr>
                <th className="px-4 py-4">Date</th>
                <th className="px-4 py-4">Week</th>
                <th className="px-4 py-4">Team</th>
                <th className="px-4 py-4">Opponent</th>
                <th className="px-4 py-4">Location</th>
                <th className="px-4 py-4">Result</th>
                <th className="px-4 py-4 text-right">Score</th>
                <th className="px-4 py-4 text-right">Pass Yds</th>
                <th className="px-4 py-4 text-right">Pass TD</th>
                <th className="px-4 py-4 text-right">INT</th>
                <th className="px-4 py-4 text-right">Rush Yds</th>
                <th className="px-4 py-4 text-right">Rush TD</th>
                <th className="px-4 py-4 text-right">Rec Yds</th>
                <th className="px-4 py-4 text-right">Rec TD</th>
              </tr>
            </thead>

            <tbody>
              {gameLog.map((game) => (
                <tr
                  key={game.game_id}
                  className="border-t border-white/5 transition hover:bg-white/5"
                >
                  <td className="px-4 py-4 whitespace-nowrap">
                    {new Date(`${game.game_date}T00:00:00`).toLocaleDateString(
                      "en-US",
                      {
                        month: "short",
                        day: "numeric",
                      },
                    )}
                  </td>

                  <td className="px-4 py-4">{game.week}</td>

                  <td className="px-4 py-4 font-semibold text-blue-400">
                    {game.player_team}
                  </td>

                  <td className="px-4 py-4">{game.opponent_team}</td>

                  <td className="px-4 py-4">{game.home_away}</td>

                  <td
                    className={`px-4 py-4 font-bold ${
                      game.result === "W"
                        ? "text-green-400"
                        : game.result === "L"
                          ? "text-red-400"
                          : "text-gray-400"
                    }`}
                  >
                    {game.result}
                  </td>

                  <td className="px-4 py-4 text-right whitespace-nowrap font-semibold">
                    {game.team_score} - {game.opponent_score}
                  </td>

                  <td className="px-4 py-4 text-right">{game.passing_yards}</td>

                  <td className="px-4 py-4 text-right">{game.passing_tds}</td>

                  <td className="px-4 py-4 text-right">{game.interceptions}</td>

                  <td className="px-4 py-4 text-right">{game.rushing_yards}</td>

                  <td className="px-4 py-4 text-right">{game.rushing_tds}</td>

                  <td className="px-4 py-4 text-right">
                    {game.receiving_yards}
                  </td>

                  <td className="px-4 py-4 text-right">{game.receiving_tds}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {gameLog.length === 0 && (
          <p className="mt-4 text-center text-sm text-gray-400">
            No game records found for this player.
          </p>
        )}
      </div>
    </>
  );
}

function TeamVsTeam({ results, season }) {
  const gameLog = results.game_log || [];

  const team1 = results.team1;
  const team2 = results.team2;

  return (
    <>
      <div className="border-b border-white/10 p-6">
        <p className="text-xs font-semibold tracking-widest text-blue-400">
          TEAM MATCHUP ANALYSIS
        </p>

        <h3 className="mt-2 text-2xl font-bold">
          {team1} vs. {team2}
        </h3>

        <p className="mt-1 text-sm text-gray-400">
          {season} NFL Season · Regular Season and Postseason
        </p>
      </div>

      {/* Matchup Summary */}
      <div className="grid gap-4 p-6 sm:grid-cols-3">
        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-400">{team1} WINS</p>
          <p className="mt-2 text-3xl font-bold text-blue-400">
            {results.team1_wins}
          </p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-400">TOTAL GAMES</p>
          <p className="mt-2 text-3xl font-bold">{results.games}</p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <p className="text-xs text-gray-400">{team2} WINS</p>
          <p className="mt-2 text-3xl font-bold text-blue-400">
            {results.team2_wins}
          </p>
        </div>
      </div>

      {results.ties > 0 && (
        <p className="px-6 pb-4 text-sm text-gray-400">
          Tied games: {results.ties}
        </p>
      )}

      {/* Game Log */}
      <div className="border-t border-white/10 p-6">
        <div className="mb-5">
          <p className="text-xs font-semibold tracking-widest text-blue-400">
            GAME-BY-GAME BREAKDOWN
          </p>
          <h4 className="mt-2 text-xl font-bold">Matchup History</h4>
        </div>

        <div className="overflow-x-auto rounded-xl border border-white/10">
          <table className="w-full text-left text-sm">
            <thead className="bg-white/5 text-xs uppercase tracking-wider text-gray-500">
              <tr>
                <th className="px-4 py-4">Date</th>
                <th className="px-4 py-4">Week</th>
                <th className="px-4 py-4">Game Type</th>
                <th className="px-4 py-4">Home</th>
                <th className="px-4 py-4">Away</th>
                <th className="px-4 py-4 text-right">Score</th>
                <th className="px-4 py-4">Winner</th>
              </tr>
            </thead>

            <tbody>
              {gameLog.map((game) => (
                <tr
                  key={game.game_id}
                  className="border-t border-white/5 transition hover:bg-white/5"
                >
                  <td className="px-4 py-4 text-gray-300">
                    {new Date(`${game.game_date}T00:00:00`).toLocaleDateString(
                      "en-US",
                      {
                        month: "short",
                        day: "numeric",
                        year: "numeric",
                      },
                    )}
                  </td>

                  <td className="px-4 py-4">{game.week}</td>

                  <td className="px-4 py-4">
                    <span
                      className={`rounded-full px-2 py-1 text-xs font-semibold ${
                        game.game_type === "REG"
                          ? "bg-blue-500/10 text-blue-400"
                          : "bg-purple-500/10 text-purple-400"
                      }`}
                    >
                      {game.game_type === "REG" ? "Regular" : game.game_type}
                    </span>
                  </td>

                  <td className="px-4 py-4 font-medium">{game.home_team}</td>

                  <td className="px-4 py-4 font-medium">{game.away_team}</td>

                  <td className="px-4 py-4 text-right font-bold">
                    {game.home_score} - {game.away_score}
                  </td>

                  <td className="px-4 py-4 font-semibold text-blue-400">
                    {game.winner === "TIE" ? "Tie" : game.winner}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {gameLog.length === 0 && (
          <p className="mt-4 text-center text-sm text-gray-400">
            No games found between these teams in {season}.
          </p>
        )}
      </div>
    </>
  );
}

function TeamStandings({ results, season, gameType, onGameTypeChange }) {
  const [sortBy, setSortBy] = useState("wins");

  const sortedRecords = [...(results.records || [])].sort((a, b) => {
    if (sortBy === "point_differential") {
      return b.point_differential - a.point_differential;
    }

    if (sortBy === "points_for" || sortBy === "points_against") {
      return b[sortBy] - a[sortBy];
    }

    return (
      b.wins - a.wins ||
      a.losses - b.losses ||
      b.point_differential - a.point_differential
    );
  });

  return (
    <>
      <div className="border-b border-white/10 p-6">
        <p className="text-xs font-semibold tracking-widest text-blue-400">
          NFL TEAM STANDINGS
        </p>
        <h3 className="mt-2 text-2xl font-bold">{season} Team Records</h3>
        <p className="mt-1 text-sm text-gray-400">
          {results.teams} teams ·{" "}
          {gameType === "REG" ? "Regular Season" : "Postseason"}
        </p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4 p-6">
        <div className="flex gap-2">
          {[
            { label: "Regular Season", value: "REG" },
            { label: "Postseason", value: "POST" },
          ].map((option) => (
            <button
              key={option.value}
              onClick={() => onGameTypeChange(option.value)}
              className={`rounded-lg px-4 py-2 text-sm font-semibold ${
                gameType === option.value
                  ? "bg-blue-600 text-white"
                  : "border border-white/10 bg-[#0b1120] text-gray-400 hover:text-white"
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>

        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="rounded-lg border border-white/10 bg-[#0b1120] px-4 py-2 text-sm text-white"
        >
          <option value="wins">Sort by Wins</option>
          <option value="point_differential">Point Differential</option>
          <option value="points_for">Points Scored</option>
          <option value="points_against">Points Allowed</option>
        </select>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-white/5 text-xs uppercase tracking-wider text-gray-500">
            <tr>
              <th className="px-4 py-4">Rank</th>
              <th className="px-4 py-4">Team</th>
              <th className="px-4 py-4 text-right">W</th>
              <th className="px-4 py-4 text-right">L</th>
              <th className="px-4 py-4 text-right">T</th>
              <th className="px-4 py-4 text-right">Win %</th>
              <th className="px-4 py-4 text-right">PF</th>
              <th className="px-4 py-4 text-right">PA</th>
              <th className="px-4 py-4 text-right">Diff</th>
              <th className="px-4 py-4 text-right">Home</th>
              <th className="px-4 py-4 text-right">Away</th>
            </tr>
          </thead>

          <tbody>
            {sortedRecords.map((team, index) => {
              const winPercentage = team.games
                ? ((team.wins + team.ties * 0.5) / team.games).toFixed(3)
                : "0.000";

              return (
                <tr
                  key={team.team}
                  className="border-t border-white/5 transition hover:bg-white/5"
                >
                  <td className="px-4 py-4 text-gray-500">{index + 1}</td>
                  <td className="px-4 py-4 font-bold text-blue-400">
                    {team.team}
                  </td>
                  <td className="px-4 py-4 text-right font-semibold text-green-400">
                    {team.wins}
                  </td>
                  <td className="px-4 py-4 text-right">{team.losses}</td>
                  <td className="px-4 py-4 text-right">{team.ties}</td>
                  <td className="px-4 py-4 text-right">{winPercentage}</td>
                  <td className="px-4 py-4 text-right">{team.points_for}</td>
                  <td className="px-4 py-4 text-right">
                    {team.points_against}
                  </td>
                  <td
                    className={`px-4 py-4 text-right font-semibold ${
                      team.point_differential > 0
                        ? "text-green-400"
                        : team.point_differential < 0
                          ? "text-red-400"
                          : "text-gray-400"
                    }`}
                  >
                    {team.point_differential > 0 ? "+" : ""}
                    {team.point_differential}
                  </td>
                  <td className="px-4 py-4 text-right whitespace-nowrap">
                    {team.home_wins}-{team.home_losses}-{team.home_ties}
                  </td>
                  <td className="px-4 py-4 text-right whitespace-nowrap">
                    {team.away_wins}-{team.away_losses}-{team.away_ties}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </>
  );
}

export default function App() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const [season, setSeason] = useState(2023);
  const [category, setCategory] = useState("rushing");
  const [view, setView] = useState("search");
  const [gameType, setGameType] = useState("REG");

  const fetchTeamStandings = async (
    selectedSeason,
    selectedGameType = gameType,
  ) => {
    try {
      setLoading(true);
      setError("");
      const response = await fetch(
        `http://localhost:8000/api/teams/records?season=${selectedSeason}&game_type=${selectedGameType}`,
      );

      if (!response.ok) {
        throw new Error("Failed to fetch team standings.");
      }

      const data = await response.json();
      setResults({
        result_type: "team_standings",
        ...data,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  async function handleSearch(e) {
    e.preventDefault();

    if (!query.trim()) return;

    setLoading(true);
    setError("");
    setResults(null);

    try {
      const response = await fetch("http://localhost:8000/api/query", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query: query.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to process your question.");
      }

      setResults(data);

      setCategory(data.category);
      setSeason(data.season);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }
  async function fetchLeaderboard() {
    setLoading(true);
    setError("");
    setResults(null);

    try {
      const endpoint = categories[category].endpoint;

      const response = await fetch(
        `http://localhost:8000/api/leaderboard/${endpoint}?season=${season}&limit=10`,
      );

      if (!response.ok) {
        throw new Error("Unable to retrieve NFL statistics.");
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }
  async function fetchLeaderboardForSeason(newSeason) {
    setLoading(true);
    setError("");
    setResults(null);

    try {
      const endpoint = categories[category].endpoint;

      const response = await fetch(
        `http://localhost:8000/api/leaderboard/${endpoint}?season=${newSeason}&limit=10`,
      );

      if (!response.ok) {
        throw new Error("Unable to retrieve NFL statistics.");
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function changeCategory(newCategory) {
    setCategory(newCategory);
    setResults(null);
    setError("");
    setLoading(true);

    try {
      const endpoint = categories[newCategory].endpoint;

      const response = await fetch(
        `http://localhost:8000/api/leaderboard/${endpoint}?season=${season}&limit=10`,
      );

      if (!response.ok) {
        throw new Error("Unable to retrieve NFL statistics.");
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }
  return (
    <div className="min-h-screen bg-[#0b1120] text-white">
      <nav className="border-b border-white/10 px-8 py-5">
        <div className="mx-auto flex max-w-6xl items-center justify-between">
          <h1 className="text-xl font-bold tracking-tight">
            <span className="text-blue-500">FOOTBALL</span> IQ
          </h1>
          <div className="flex items-center gap-3">
            <button
              onClick={() => {
                setView("search");
                setError("");
                fetchLeaderboard();
              }}
              className={`rounded-lg px-4 py-2 text-sm font-semibold ${
                view === "search"
                  ? "bg-blue-600 text-white"
                  : "text-gray-400 hover:text-white"
              }`}
            >
              Player Stats
            </button>

            <button
              onClick={() => {
                setView("standings");
                setError("");
                fetchTeamStandings(season, gameType);
              }}
              className={`rounded-lg px-4 py-2 text-sm font-semibold ${
                view === "standings"
                  ? "bg-blue-600 text-white"
                  : "text-gray-400 hover:text-white"
              }`}
            >
              Standings
            </button>
          </div>
        </div>
      </nav>
      {view === "search" && (
        <main className="mx-auto max-w-4xl px-6 pt-28">
          <section className="text-center">
            <p className="mb-5 text-xs font-bold tracking-[0.3em] text-blue-400">
              THE NFL STATISTICS ENGINE
            </p>

            <h2 className="text-5xl font-bold tracking-tight md:text-6xl">
              Ask the <span className="text-blue-500">numbers.</span>
            </h2>

            <p className="mx-auto mt-5 max-w-xl text-gray-400">
              Search NFL statistics using natural language. Compare players,
              explore historical seasons, and analyze matchups.
            </p>
          </section>

          <form onSubmit={handleSearch} className="mt-12">
            <div className="flex rounded-xl border border-white/10 bg-[#151f32] p-2 shadow-xl focus-within:border-blue-500">
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask anything about NFL statistics..."
                className="min-w-0 flex-1 bg-transparent px-4 py-3 text-sm outline-none placeholder:text-gray-500"
              />

              <button
                type="submit"
                disabled={loading}
                className="rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold transition hover:bg-blue-500 disabled:opacity-50"
              >
                {loading ? "Searching..." : "Search"}
              </button>
            </div>
          </form>

          <section className="mt-6 flex flex-wrap items-center justify-center gap-3">
            <label className="text-sm text-gray-400">Season</label>

            <select
              value={season}
              onChange={(e) => {
                const newSeason = Number(e.target.value);
                setSeason(newSeason);
                fetchLeaderboardForSeason(newSeason);
              }}
              className="rounded-lg border border-white/10 bg-[#151f32] px-4 py-2 text-sm text-white outline-none"
            >
              {Array.from({ length: 2025 - 1999 + 1 }, (_, i) => 2025 - i).map(
                (year) => (
                  <option key={year} value={year}>
                    {year}
                  </option>
                ),
              )}
            </select>
          </section>

          <section className="mt-8">
            <div className="flex justify-center gap-2">
              {Object.entries(categories).map(([key, value]) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => changeCategory(key)}
                  className={`rounded-lg px-6 py-3 text-sm font-semibold transition ${
                    category === key
                      ? "bg-blue-600 text-white"
                      : "border border-white/10 bg-[#151f32] text-gray-400 hover:text-white"
                  }`}
                >
                  {value.label}
                </button>
              ))}
            </div>
          </section>

          <section className="mt-10">
            <p className="mb-4 text-xs font-semibold tracking-widest text-gray-500">
              TRY SEARCHING
            </p>

            <div className="flex flex-wrap gap-3">
              {suggestions.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  onClick={() => setQuery(suggestion)}
                  className="rounded-full border border-white/10 bg-[#151f32] px-4 py-2 text-sm text-gray-300 transition hover:border-blue-500 hover:text-white"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </section>

          {loading && (
            <p className="mt-12 text-center text-sm text-blue-400">
              Searching NFL statistics...
            </p>
          )}

          {error && (
            <p className="mt-12 rounded-lg border border-red-500/20 bg-red-500/10 p-4 text-center text-sm text-red-300">
              {error}
            </p>
          )}

          {results && (
            <section className="mt-12 overflow-hidden rounded-xl border border-white/10 bg-[#151f32]">
              {results.result_type === "comparison" ? (
                <PlayerComparison
                  results={results.results}
                  season={results.season}
                />
              ) : results.result_type === "player_game_log" ? (
                <PlayerGameLog
                  results={results.results}
                  season={results.season}
                />
              ) : results.result_type === "team_matchup" ? (
                <TeamVsTeam results={results.results} season={results.season} />
              ) : results.result_type === "matchup" ? (
                <PlayerVsTeam
                  results={results.results}
                  season={results.season}
                />
              ) : results.result_type === "player" ? (
                <>
                  <div className="border-b border-white/10 p-6">
                    <p className="text-xs font-semibold tracking-widest text-blue-400">
                      PLAYER PROFILE
                    </p>

                    <h3 className="mt-2 text-2xl font-bold">
                      {results.results[0]?.player || "Player"}
                    </h3>

                    <p className="mt-1 text-sm text-gray-400">
                      {results.results[0]?.position} · {results.season} Regular
                      Season
                    </p>
                  </div>

                  {results.results.length > 0 ? (
                    <>
                      {/* Team Record */}
                      <div className="grid grid-cols-2 gap-4 p-6 sm:grid-cols-4">
                        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-4">
                          <p className="text-xs text-gray-400">Team Record</p>
                          <p className="mt-1 text-2xl font-bold">
                            {results.results[0].wins}-
                            {results.results[0].losses}
                            {results.results[0].ties > 0 &&
                              `-${results.results[0].ties}`}
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-4">
                          <p className="text-xs text-gray-400">Points Scored</p>
                          <p className="mt-1 text-2xl font-bold">
                            {Number(
                              results.results[0].points_for,
                            ).toLocaleString()}
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-4">
                          <p className="text-xs text-gray-400">
                            Points Allowed
                          </p>
                          <p className="mt-1 text-2xl font-bold">
                            {Number(
                              results.results[0].points_against,
                            ).toLocaleString()}
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-4">
                          <p className="text-xs text-gray-400">Games Played</p>
                          <p className="mt-1 text-2xl font-bold">
                            {results.results[0].games}
                          </p>
                        </div>
                        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-4">
                          <p className="text-xs text-gray-400">Home Record</p>
                          <p className="mt-1 text-2xl font-bold">
                            {results.results[0].home_wins}-
                            {results.results[0].home_losses}
                            {results.results[0].home_ties > 0 &&
                              `-${results.results[0].home_ties}`}
                          </p>
                        </div>

                        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-4">
                          <p className="text-xs text-gray-400">Away Record</p>
                          <p className="mt-1 text-2xl font-bold">
                            {results.results[0].away_wins}-
                            {results.results[0].away_losses}
                            {results.results[0].away_ties > 0 &&
                              `-${results.results[0].away_ties}`}
                          </p>
                        </div>
                      </div>
                      <div className="px-6 pb-6">
                        <p className="mb-2 text-xs text-gray-400">
                          TEAMS PLAYED FOR
                        </p>

                        <div className="flex flex-wrap gap-2">
                          {results.results[0].teams_played_for.map((team) => (
                            <span
                              key={team}
                              className="rounded-lg border border-blue-400/30 bg-blue-400/10 px-3 py-2 text-sm font-semibold text-blue-400"
                            >
                              {team}
                            </span>
                          ))}
                        </div>
                      </div>
                      {/* Existing Player Stats */}
                      <div className="grid gap-4 p-6 sm:grid-cols-2 lg:grid-cols-3">
                        {playerStatGroups.map((group) => {
                          const availableStats = group.stats.filter(
                            (stat) =>
                              results.results[0][stat.key] !== null &&
                              results.results[0][stat.key] !== undefined,
                          );

                          return (
                            <div
                              key={group.title}
                              className="rounded-xl border border-white/10 bg-[#0b1120] p-5"
                            >
                              <h4 className="mb-4 text-sm font-semibold text-blue-400">
                                {group.title}
                              </h4>

                              <div className="space-y-4">
                                {availableStats.map((stat) => (
                                  <div key={stat.key}>
                                    <p className="text-xs text-gray-500">
                                      {stat.label}
                                    </p>

                                    <p className="mt-1 text-2xl font-bold">
                                      {Number(
                                        results.results[0][stat.key] ?? 0,
                                      ).toLocaleString()}
                                    </p>
                                  </div>
                                ))}
                              </div>
                            </div>
                          );
                        })}
                      </div>

                      {/* Home vs Away Performance */}
                      <div className="border-t border-white/10 p-6">
                        <div className="mb-5">
                          <p className="text-xs font-semibold tracking-widest text-blue-400">
                            PERFORMANCE SPLITS
                          </p>
                          <h4 className="mt-2 text-xl font-bold">
                            Home vs. Away
                          </h4>
                          <p className="mt-1 text-sm text-gray-400">
                            Statistical production and averages by game location
                          </p>
                        </div>

                        <div className="grid gap-4 sm:grid-cols-2">
                          {[
                            {
                              label: "HOME",
                              games: results.results[0]?.home_games ?? 0,
                              color: "text-green-400",
                              prefix: "home_",
                            },
                            {
                              label: "AWAY",
                              games: results.results[0]?.away_games ?? 0,
                              color: "text-orange-400",
                              prefix: "away_",
                            },
                          ].map((location) => {
                            const player = results.results[0];

                            const stats = [
                              { label: "Passing Yards", key: "passing_yards" },
                              { label: "Passing TDs", key: "passing_tds" },
                              { label: "Interceptions", key: "interceptions" },
                              { label: "Rushing Yards", key: "rushing_yards" },
                              { label: "Rushing TDs", key: "rushing_tds" },
                              {
                                label: "Receiving Yards",
                                key: "receiving_yards",
                              },
                              { label: "Receiving TDs", key: "receiving_tds" },
                              { label: "Receptions", key: "receptions" },
                            ];

                            return (
                              <div
                                key={location.label}
                                className="rounded-xl border border-white/10 bg-[#0b1120] p-5"
                              >
                                <div className="mb-5 flex items-center justify-between">
                                  <h5 className={`font-bold ${location.color}`}>
                                    {location.label}
                                  </h5>
                                  <span className="text-xs text-gray-500">
                                    {location.games} games
                                  </span>
                                </div>

                                <div className="space-y-4">
                                  {stats.map((stat) => {
                                    const total =
                                      player[`${location.prefix}${stat.key}`] ??
                                      0;

                                    const average =
                                      location.games > 0
                                        ? (total / location.games).toFixed(1)
                                        : "0.0";

                                    return (
                                      <div
                                        key={stat.key}
                                        className="flex items-center justify-between border-b border-white/5 pb-3 last:border-0"
                                      >
                                        <div>
                                          <p className="text-sm text-gray-400">
                                            {stat.label}
                                          </p>
                                          <p className="text-lg font-bold">
                                            {Number(total).toLocaleString()}
                                          </p>
                                        </div>

                                        <div className="text-right">
                                          <p className="text-xs text-gray-500">
                                            Per game
                                          </p>
                                          <p className="font-semibold text-blue-400">
                                            {average}
                                          </p>
                                        </div>
                                      </div>
                                    );
                                  })}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    </>
                  ) : (
                    <p className="p-6 text-center text-gray-400">
                      No statistics found for this player.
                    </p>
                  )}

                  <div className="grid grid-cols-3 gap-4 border-t border-white/10 px-6 py-5">
                    <div>
                      <p className="text-xs text-gray-500">GAMES PLAYED</p>
                      <p className="mt-1 text-xl font-bold">
                        {results.results[0]?.games ?? 0}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-gray-500">HOME GAMES</p>
                      <p className="mt-1 text-xl font-bold text-green-400">
                        {results.results[0]?.home_games ?? 0}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-gray-500">AWAY GAMES</p>
                      <p className="mt-1 text-xl font-bold text-orange-400">
                        {results.results[0]?.away_games ?? 0}
                      </p>
                    </div>
                  </div>
                </>
              ) : (
                <>
                  <div className="flex items-center justify-between border-b border-white/10 p-6">
                    <div>
                      <h3 className="text-lg font-semibold">
                        {results.question || categories[category].title}
                      </h3>

                      <p className="mt-1 text-sm text-gray-400">
                        {results.season} Regular Season
                      </p>
                    </div>

                    <span className="rounded-full bg-blue-500/10 px-3 py-1 text-xs text-blue-400">
                      {results.count} Players
                    </span>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead className="bg-white/5 text-xs uppercase tracking-wider text-gray-500">
                        <tr>
                          <th className="px-6 py-4">Rank</th>
                          <th className="px-6 py-4">Player</th>
                          <th className="px-6 py-4">Position</th>

                          {categories[category].columns.map((column) => (
                            <th
                              key={column.key}
                              className="px-6 py-4 text-right"
                            >
                              {column.label}
                            </th>
                          ))}
                        </tr>
                      </thead>

                      <tbody>
                        {results.results.map((player, index) => (
                          <tr
                            key={`${player.player}-${index}`}
                            className="border-t border-white/5 transition hover:bg-white/5"
                          >
                            <td className="px-6 py-4 text-gray-500">
                              {index + 1}
                            </td>

                            <td className="px-6 py-4 font-medium">
                              {player.player}
                            </td>

                            <td className="px-6 py-4 text-gray-400">
                              {player.position}
                            </td>

                            {categories[category].columns.map((column) => (
                              <td
                                key={column.key}
                                className={`px-6 py-4 text-right ${
                                  column.key.includes("yards")
                                    ? "font-semibold text-blue-400"
                                    : "text-gray-300"
                                }`}
                              >
                                {(player[column.key] ?? 0).toLocaleString()}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </>
              )}
            </section>
          )}

          {!results && !loading && !error && (
            <div className="mt-16 border-t border-white/10 pt-10 text-center">
              <p className="text-sm text-gray-500">
                Your NFL statistics workspace
              </p>
              <p className="mt-2 text-xs text-gray-600">
                Historical player stats • Season leaders • Matchup analysis
              </p>
            </div>
          )}
        </main>
      )}
      {view === "standings" && results?.result_type === "team_standings" && (
        <section className="mx-auto mt-12 max-w-6xl overflow-hidden rounded-xl border border-white/10 bg-[#151f32]">
          <div className="flex items-center gap-3 border-b border-white/10 p-6">
            <label className="text-sm text-gray-400">Season</label>

            <select
              value={season}
              onChange={(e) => {
                const newSeason = Number(e.target.value);
                setSeason(newSeason);
                fetchTeamStandings(newSeason, gameType);
              }}
              className="rounded-lg border border-white/10 bg-[#0b1120] px-4 py-2 text-sm text-white"
            >
              {Array.from({ length: 2025 - 1999 + 1 }, (_, i) => 2025 - i).map(
                (year) => (
                  <option key={year} value={year}>
                    {year}
                  </option>
                ),
              )}
            </select>
          </div>

          <TeamStandings
            results={results}
            season={season}
            gameType={gameType}
            onGameTypeChange={(newGameType) => {
              setGameType(newGameType);
              fetchTeamStandings(season, newGameType);
            }}
          />
        </section>
      )}
    </div>
  );
}
