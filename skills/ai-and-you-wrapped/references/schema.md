# book.json

All text is plain. `build_book.py` trims anything longer than the limits below.
Leave a field out (or empty) when you do not know it. The book hides or marks missing parts.

```json
{
  "vendor": "Claude",
  "year": 2026,
  "name": "Sam",
  "generated": "2026-12-13",
  "story": {
    "headline": "The year your side projects turned into a business.",
    "builds": [
      {"name": "Trip splitter", "what": "Shared-expense app, live with real trips", "month": 8}
    ],
    "topics": [
      {"name": "Automation", "weight": 4, "note": "Newsletter, scrapers, pipelines"}
    ],
    "quotes": [
      {"text": "I want to go beyond the applying and focus on creating.", "from": "You, July"}
    ],
    "badges": [
      {"label": "Night owl", "why": "Chats often ran past midnight"}
    ],
    "skills_2027": [
      {"name": "Agent evals", "why": "Measure your agents, don't vibe-check them"}
    ],
    "postcard": {"title": "First paying client", "text": "One sentence about the moment.", "date": "2026-10-31"},
    "playbook": {
      "bets": [{"title": "Take the app past the pilot", "why": "One sentence on why, tied to a stated goal."}],
      "keep": ["Building for people you know"],
      "stop": ["Starting a build before the last ships"]
    },
    "closing": "Two sentences in your own voice."
  }
}
```

`stats` and `source` come from `scripts/export_stats.py` and are added with `--stats`.
Do not write them by hand.

## Limits

| Field | Max items | Max characters |
|---|---|---|
| headline | 1 | 80 |
| builds | 6 | name 28, what 70; month 1–12 |
| topics | 6 | name 22, note 40; weight 1–5 |
| quotes | 2 | text 140, from 40 |
| badges | 3 | label 22, why 50 |
| skills_2027 | 4 | name 28, why 60 |
| postcard | 1 | title 40, text 170; date YYYY-MM-DD |
| playbook.bets | 3 | title 50, why 95 |
| playbook.keep / stop | 3 each | 52 |
| closing | 1 | 170 |
| name | 1 | 24 |

## stats (for reference)

| Key | From export | From chat list |
|---|---|---|
| active_days, chats, months[12], weekdays[7] (Mon first), hours[24] | yes | yes (by last-updated time) |
| peak_day, peak_hour, longest_streak, busiest_day, first_entry | yes | yes |
| messages (sent by the user), words (both sides), avg_turns, longest_chat | yes | no |

`source.stats` is `export`, `estimate` or `none`. With `estimate`, the book puts "≈" before each number.

## Card pack

The pack (`--variant pack`) uses this same file. It picks up to 5 cards by itself, in this order:
the postcard moment, longest streak, days active, messages (or chats), builds, then one badge,
one topic, peak hour, words and one quote. The first card it picks is legendary, the next epic,
then two rare and one common. Cards are revealed from common to legendary.
