# AI & You – Wrapped

Your year with Claude, ChatGPT or Gemini, in one of two forms:

- **Field book.** A book you flip through. Six spreads: your year, what you built, how you worked, what it covered, your rhythm, and a playbook for next year. Each app gets its own cover color and line art.
- **Card pack.** A foil pack you swipe to tear open. Your top 5 stats and achievements pop out as cards, from common to legendary, with glow, shine and sound.

Both end with a share card (PNG) for LinkedIn or anywhere else.

Unofficial. Not made by Anthropic, OpenAI or Google.

**See a demo** (a made-up person):

- Book: https://prasync.github.io/ai-and-you-wrapped/
- Card pack: https://prasync.github.io/ai-and-you-wrapped/pack.html

Add `#gemini` or `#chatgpt` to either link to switch the app.

## Install

- **Zip:** download `ai-and-you-wrapped.zip` from the [latest release](https://github.com/PRasync/ai-and-you-wrapped/releases/latest) and upload it on your app's skills page.
- **Skills CLI:** `npx skills add PRasync/ai-and-you-wrapped`
- **By hand:** copy `skills/ai-and-you-wrapped/` into your agent's skills folder.

## Run it

1. Add the skill in your AI app.
   - Claude: add it in your skills settings.
   - ChatGPT: Skills in the desktop app, or inside a plugin.
   - Gemini: Settings, Skills, Create, Upload.
2. In a new chat, say: **"Make my 2026 wrapped."**
3. Answer up to four quick questions, including book, card pack or both. You get an HTML file for each:
   - Claude publishes it as an artifact.
   - ChatGPT gives the file and an HTML block with Preview.
   - Gemini opens it in Canvas.

## Exact numbers

The story comes from your AI's memory. Numbers come only from real timestamps:

| Source | Numbers |
|---|---|
| Your export file, attached in the chat or dropped on the book's last page | Exact: days, chats, messages, words, streak, peak hour, longest chat |
| Claude's chat list, read from inside the chat | Estimated (marked ≈). Chats inside Projects are left out. |
| Nothing | Story only. Number pages say "Add your export". |

Get your export:

- **Claude:** Settings, Privacy, Export data (web or desktop app).
- **ChatGPT:** Settings, Data controls, Export data.
- **Gemini:** takeout.google.com. Tick My Activity, choose only Gemini Apps, and set the format to JSON.

The book reads the export in your browser. Nothing is uploaded.

## Privacy

No telemetry. The skill uses only your AI's memory and files you give it. The book is one offline HTML file that loads nothing from the internet and sends nothing anywhere.

## No skill support? Use this prompt

Paste this into any AI app that has memory turned on:

> Using your memory of me and our past chats, write my year-in-review as JSON only, in this shape:
> `{"vendor":"<your name>","year":2026,"name":"<my name>","story":{"headline":"","builds":[{"name":"","what":"","month":1}],"topics":[{"name":"","weight":3,"note":""}],"quotes":[{"text":"","from":""}],"badges":[{"label":"","why":""}],"skills_2027":[{"name":"","why":""}],"postcard":{"title":"","text":"","date":"YYYY-MM-DD"},"playbook":{"bets":[{"title":"","why":""}],"keep":[""],"stop":[""]},"closing":""}}`
> Up to 6 builds and topics, 2 quotes in my exact words (skip if unsure), 3 badges, 4 skills, 3 bets, 3 keep, 3 stop. Use only things I did or said. Leave out health, money, family, job search and private names. Do not invent any numbers.

Save the reply as `book.json`, open `skills/ai-and-you-wrapped/assets/book.html`, go to the last page and drop `book.json` on it. Then drop your export for the numbers.

## Files

All skill files live in `skills/ai-and-you-wrapped/`.

| File | What it does |
|---|---|
| `SKILL.md` | Steps the AI follows |
| `assets/book.html` | The book: one HTML file, no build step |
| `assets/pack.html` | The card pack: one HTML file, same data |
| `scripts/export_stats.py` | Counts stats from an export, or estimates them from a chat list |
| `scripts/build_book.py` | Puts your data into the book and trims long text |
| `references/schema.md` | The data shape and length limits |
| `references/vendors.md` | What each app offers for memory, exports and output |
| `docs/index.html`, `docs/pack.html` (repo root) | The demos on GitHub Pages |

The book uses the fonts already on your device, so it works offline. Sounds are made in the browser.

## License

MIT. See `LICENSE`.
