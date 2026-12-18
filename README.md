# Bzzoiro Sports Data MCP

[![Bzzoiro Sports Data MCP server](https://glama.ai/mcp/servers/bzzoiro/bzzoiro-sports-mcp/badges/score.svg)](https://glama.ai/mcp/servers/bzzoiro/bzzoiro-sports-mcp)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-bzzoiro-bzzoiro-sports-mcp-1b3e0008/badge.svg)](https://www.tensorblock.co/mcp/servers/github-bzzoiro-bzzoiro-sports-mcp-1b3e0008)


MCP server for [Bzzoiro Sports Data](https://sports.bzzoiro.com): live
scores, fixtures, lineups, shot-level xG, player and team stats, standings,
predictions and bookmaker odds, as tools for Claude and any MCP client.
**Needs:** a free Bzzoiro Sports Data account and its API key (football is
free; other sports need the Sports Addon). No other service to run.

Two ways to use it:

- **Remote (recommended):** add `https://sports.bzzoiro.com/mcp` to your client
  and sign in with OAuth. Nothing to install.
- **Local (stdio):** this repository's `bzzoiro-sports-mcp` command, for clients
  that only run local servers. It forwards every MCP message to the hosted
  server with your key, so it always has the current tools. Pure Python
  standard library, no dependencies.

The full tool definitions, with input schemas, are in [`tools.json`](tools.json).

## Endpoints

| Sport | URL | Tools | Plan |
|---|---|---|---|
| Football | `https://sports.bzzoiro.com/mcp` | 36 | Free |
| Tennis | `https://sports.bzzoiro.com/tennis/mcp` | 9 | Sports Addon |
| CS2 | `https://sports.bzzoiro.com/csgo/mcp` | 10 | Sports Addon |
| Darts | `https://sports.bzzoiro.com/darts/mcp` | 7 | Sports Addon |
| Hockey | `https://sports.bzzoiro.com/hockey/mcp` | 6 | Sports Addon |
| Basketball | `https://sports.bzzoiro.com/basketball/mcp` | 12 | Sports Addon |
| Padel | `https://sports.bzzoiro.com/padel/mcp` | 7 | Sports Addon |
| Horse racing | `https://sports.bzzoiro.com/horseracing/mcp` | 12 | Sports Addon |

Football is free with an account. The other sports need the
[Sports Addon](https://sports.bzzoiro.com/pricing/).

## Connect

**Claude (claude.ai, desktop, mobile):** Settings → Connectors → Add custom
connector → paste `https://sports.bzzoiro.com/mcp` → sign in.

**Claude Code:**

```bash
claude mcp add --transport http bzzoiro https://sports.bzzoiro.com/mcp
```

**Project config (`.mcp.json`):** this repository ships one; copy it into your
project to give every MCP client there the football server:

```json
{
  "mcpServers": {
    "bzzoiro-sports": {"type": "http", "url": "https://sports.bzzoiro.com/mcp"}
  }
}
```

**Any other client:** streamable HTTP at the URLs above.

## Install the local server (stdio)

Requires Python 3.9+. With [uv](https://docs.astral.sh/uv/):

```bash
uvx --from git+https://github.com/bzzoiro/bzzoiro-sports-mcp bzzoiro-sports-mcp
```

or with pip:

```bash
pip install git+https://github.com/bzzoiro/bzzoiro-sports-mcp
bzzoiro-sports-mcp
```

Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "bzzoiro-sports": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/bzzoiro/bzzoiro-sports-mcp", "bzzoiro-sports-mcp"],
      "env": {"BSD_API_KEY": "YOUR_API_KEY"}
    }
  }
}
```

### Environment variables

| Variable | Required | Default | Meaning |
|---|---|---|---|
| `BSD_API_KEY` | yes | – | Your API key, from your account at [sports.bzzoiro.com](https://sports.bzzoiro.com) |
| `BSD_MCP_URL` | no | `https://sports.bzzoiro.com/mcp` | Endpoint to use, e.g. `https://sports.bzzoiro.com/tennis/mcp` for tennis |

## Authentication

- **OAuth 2.0** (authorization code + PKCE S256, dynamic client registration).
  Clients discover it from the `401` and
  `https://sports.bzzoiro.com/.well-known/oauth-protected-resource/mcp`.
- **API token**, for scripts: `Authorization: Token YOUR_API_KEY`. Get a free
  key at [sports.bzzoiro.com](https://sports.bzzoiro.com).

`initialize` and `tools/list` answer without a token so clients can validate
the URL; every `tools/call` needs one.

## Tools

Every tool is read-only (`readOnlyHint: true`): nothing you call changes data.

### Football

| Tool | What it does |
|---|---|
| `search_matches` | Find football matches by team, league, date range or status |
| `get_match_detail` | Everything about one match in a single, larger response: lineups (confirmed or predicted), incidents, live stats (possession, shots, xG), od |
| `get_match_h2h` | Only the head-to-head history of the two teams in one match: total meetings, wins, draws and losses, goals, win rates and the list of recent |
| `get_match_lineups` | Only the lineups of one match: confirmed starters and substitutes once announced, otherwise a predicted starting XI with a confidence score  |
| `get_match_incidents` | Only the minute-by-minute timeline of one match: goals, yellow and red cards, substitutions, VAR decisions and penalties |
| `get_match_shotmap` | Only the shots of one finished or in-play match, one row per shot: pitch coordinates, xG, body part, situation and outcome |
| `get_live_scores` | Every football match in play right now: score, minute, incidents and live statistics |
| `search_teams` | Search football teams by country or league |
| `get_team_detail` | Get a team profile including current coach and the latest 20 social items (tweets + highlight videos) linked to the club |
| `get_team_fixtures` | Get upcoming and recent matches for a team |
| `get_team_squad` | Get all current players (squad) of a team, each with their availability (available / injured / doubtful / suspended), the reason and the exp |
| `list_venues` | List football venues (stadiums/arenas) with city, country, capacity, and the team that plays home there |
| `get_venue` | Get a venue (stadium) by ID with its home team |
| `search_players` | Search football players by name, team, nationality, or position |
| `get_player_detail` | Get full player profile: bio, market value, current team, national team, transfers history, skill attributes (attacking/technical/tactical/d |
| `get_player_market_value` | Market value history of a player in EUR: one point each time the value changed, oldest first (from December 2025, refreshed weekly) |
| `get_player_stats` | Get per-match player statistics (goals, xG, assists, passes, tackles, rating, ai_points) plus bsd_rating, our own 3-10 match rating, with bs |
| `list_leagues` | List all 34 football leagues with current season info |
| `get_standings` | Get league standings: points, W/D/L, goals, xG, form, and the qualification or relegation zone each position sits in |
| `get_season_projections` | Season projections for a league: 10,000 simulations of the rest of the season give each team's probability of finishing first (the title), o |
| `get_predictions` | Pre-match forecasts for many matches at once, filterable by team, league, season and upcoming or past: home/draw/away, expected goals, over/ |
| `compare_odds` | Every bookmaker's price for every market of ONE match, one row per bookmaker and outcome: decimal_odds, previous_decimal_odds, is_max_quote  |
| `get_best_odds` | Only the single best decimal price per outcome across all bookmakers, for MANY upcoming matches at once, filterable by league and days ahead |
| `list_bookmakers` | Reference list of the bookmakers we observe: slug, display name and country |
| `get_polymarket_odds` | Prices from the Polymarket prediction market, not from bookmakers, for one match: 1X2, over/under, BTTS, half-time, handicaps and exact scor |
| `search_managers` | Search head coaches by name, tactical profile, or team |
| `get_manager_detail` | Get full manager profile: tactical fingerprint, preferred formations, pressing intensity (0-1), defensive line (low/mid/high), top tactical  |
| `list_seasons` | List seasons per league (e.g |
| `get_season` | Get a single season by ID with league info and date range |
| `list_referees` | List referees with career stats (games, yellow/red cards) and per-match aggregates (goals, fouls, cards) |
| `list_social_items` | List social items (official club tweets, YouTube match-highlight videos, and editorial news articles) linked to teams, events, players or ma |
| `list_tv_channels` | List official TV broadcast channels per country |
| `list_broadcasts` | List event-to-channel broadcast mappings — which licensed TV channel shows which match, in which country, at what time |
| `get_money` | Weight of Money for one match: how much money is actually matched on each selection, its share of that market, the price attached to it and  |
| `get_money_history` | How the money split on a match moved over time — the series behind the current numbers, oldest first |
| `list_money_movers` | Selections across all covered matches where the share of money and the price-implied probability disagree most |

### Tennis

| Tool | What it does |
|---|---|
| `list_tournaments` | List active tennis tournaments |
| `list_players` | List tennis players |
| `search_players` | Search tennis players by name fragment |
| `list_matches` | List tennis matches by status and date window |
| `get_match` | Get tennis match details by ID |
| `get_match_h2h` | Head-to-head record and last 5 matches for each player in a tennis match |
| `get_match_win_probability` | Live win probability for a tennis singles match: the current chance each player wins, fair (no-margin) decimal odds, and the timeline of how |
| `get_predictions` | List tennis match predictions for upcoming matches |
| `get_rankings` | Latest ATP or WTA rankings |

### CS2

| Tool | What it does |
|---|---|
| `list_tournaments` | List active CS2 tournaments (ESL Pro League, BLAST, IEM, etc.) |
| `list_teams` | List CS2 teams |
| `search_teams` | Search CS2 teams by name fragment |
| `search_players` | Search CS2 players by nickname |
| `list_matches` | List CS2 matches by status and date window |
| `get_match` | Get CS2 match details by ID, with each side's ELO going into the match |
| `get_predictions` | List CS2 match predictions for upcoming matches |
| `get_team` | Get CS2 team profile: ELO rating, win rate, recent form (W/L), map pool winrates, and round winrate stats |
| `get_player` | Get CS2 player profile with career averages: KD, damage, headshot %, opening kills, AWP usage, clutch rounds |
| `get_tournament` | Get CS2 tournament detail with live, upcoming, and recent results |

### Darts

| Tool | What it does |
|---|---|
| `list_tournaments` | List active darts tournaments |
| `list_players` | List darts players sorted by ELO |
| `search_players` | Search darts players by name |
| `list_matches` | List darts matches by status and date |
| `get_match` | Darts match details by ID |
| `get_predictions` | Upcoming darts match predictions |
| `get_rankings` | Latest darts rankings (PDC, ProTour, etc.) |

### Hockey

| Tool | What it does |
|---|---|
| `list_leagues` | List active hockey leagues (NHL, KHL, SHL, etc.) |
| `list_teams` | List hockey teams sorted by ELO |
| `search_teams` | Search hockey teams by name |
| `list_matches` | List hockey matches by status and date |
| `get_match` | Hockey match details by ID |
| `get_predictions` | Upcoming hockey match predictions |

### Basketball

| Tool | What it does |
|---|---|
| `list_leagues` | List active basketball leagues (NBA, EuroLeague, ACB, Lega A, BBL, Eurocup) |
| `list_teams` | List basketball teams sorted by ELO |
| `search_teams` | Search basketball teams by name |
| `list_events` | List basketball events by status and date window |
| `get_event` | Basketball event details (incl |
| `get_predictions` | Upcoming basketball ELO predictions sorted by confidence |
| `search_players` | Search basketball players by name |
| `get_player` | Basketball player detail with season averages (ppg/rpg/apg, etc.) |
| `get_box_score` | Per-player box score for a finished basketball event |
| `get_team_stats` | Team-level scoring/rebound/lead breakdown for a finished basketball event |
| `get_pregame` | Pre-game bundle for a scheduled basketball event: head coaches, venue, season standings, form streaks, players to watch |
| `get_standings` | League standings table for a basketball league |

### Padel

| Tool | What it does |
|---|---|
| `list_tournaments` | List padel tournaments |
| `list_pairs` | List padel pairs, best Elo first |
| `search_pairs` | Find a pair by name, e.g |
| `search_players` | Find a padel player by name, with the pairs they play in |
| `list_matches` | List padel matches |
| `get_match` | One padel match with both pairs, their players, the set scores and, for matches still to be played, win probabilities and score probabilitie |
| `get_pair` | One pair: its two players, Elo, record and recent matches |

### Horse racing

| Tool | What it does |
|---|---|
| `list_meetings` | List horse racing meetings |
| `list_races` | List races |
| `get_race` | Race details by ID, including all runners (brief) |
| `list_runners` | List all runners for a given race |
| `get_runner` | Full runner details (commentary, current odds, SP, stats) |
| `compare_odds` | Bookmaker odds across all books for a runner |
| `search_horses` | Search horses by name fragment |
| `search_jockeys` | Search jockeys by name fragment |
| `search_trainers` | Search trainers by name fragment |
| `get_horse` | Horse profile with last 10 runs |
| `get_jockey` | Jockey profile with last 10 rides |
| `next_to_jump` | Races starting in the next 30 minutes, all countries |

## Try it on Glama

Our [Glama listing](https://glama.ai/mcp/servers/bzzoiro/bzzoiro-sports-mcp) lets you
browse every tool and its quality score, and test the server online with the
[MCP Inspector](https://glama.ai/mcp/inspector) before installing anything.

## Links

- Docs: https://sports.bzzoiro.com/docs/mcp/
- REST API: https://sports.bzzoiro.com/docs/
- Privacy policy: https://sports.bzzoiro.com/docs/privacy/
- Status: https://sports.bzzoiro.com/status/
- Support: sports@bzzoiro.com

## License

The documentation in this repository is MIT licensed. Use of the hosted
servers is subject to the [terms](https://sports.bzzoiro.com/docs/terms/).
