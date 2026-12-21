---
name: ai-and-you-wrapped
description: Make the user's "[Vendor] & You – Wrapped" for the year from their chats with you, as a page-turning HTML field book that ends in a next-year playbook, or as a foil card pack they tear open to reveal their top 5 cards. Use when the user asks for their wrapped, year in review, year recap, yearbook, card pack or a plan for next year based on their chats with Claude, ChatGPT or Gemini.
---

# [Vendor] & You – Wrapped

You make one self-contained HTML file: the book (`assets/book.html`) or the card pack (`assets/pack.html`), filled with the user's data.
The story comes from your memory of the user. The numbers come only from real timestamps.

## Privacy

- Use only what you already have: your memory of the user, past chats, and files the user gives you.
- Send nothing anywhere. No telemetry, no uploads, no web requests.
- The book is one offline HTML file. It loads nothing from the internet.

## 1. Set the basics

- `vendor`: your product name, as the user knows you: `Claude`, `ChatGPT` or `Gemini`.
- `year`: the current year. In January or February, ask if they mean last year.
- `name`: what the user likes to be called. Take it from memory if you know it.

## 2. Ask once, briefly

Send one short message with at most four questions, each with a default:

1. Book, card pack, or both (default: book). The book is a page-turning field journal. The card pack is a foil pack the user tears open to reveal their top 5 cards.
2. Name on the cover (default: the name you know).
3. Numbers: attach an export now for exact counts, or go without (default: go without).
4. Anything to keep out (default: nothing extra).

If the user already said "just build it", skip this step and use the defaults.

## 3. Get the numbers. Never invent them.

Use the first source that you have:

1. **Export file attached.** Run:
   `python3 scripts/export_stats.py <files> --year <year> --tz <user time zone> > stats.json`
   It reads Claude, ChatGPT and Gemini exports, as .zip or .json. Source becomes `export`.
2. **A tool that lists the user's past chats with dates.** Page through the whole year.
   Save one JSON line per chat with `updated_at` and `title`. Then run:
   `python3 scripts/export_stats.py --chat-list chats.jsonl --year <year> --tz <tz> --note "<what is missing>"`
   Source becomes `estimate`. Say what the list leaves out (for example, chats inside Projects).
3. **Neither.** Leave `stats` empty. The book shows "Add your export" on those pages, and the user can drop the export on the last page later.

Do not estimate counts from memory. A wrong number is worse than a blank.
Time zone: use the user's zone if you know it. Otherwise use UTC and say so.

## 4. Write the story from memory

Use your saved memory and past-chat search. Use only things the user did or said.
Fill the fields in `references/schema.md`. Short rules:

- `headline`: the year in one sentence.
- `builds`: up to 6 things the user made or shipped, with month.
- `topics`: up to 6 big threads, weight 1 to 5.
- `quotes`: up to 2 of the user's own lines, word for word, from past chats. If you cannot find exact words, leave this empty.
- `badges`: up to 3, each backed by data or memory (for example, "Night owl" only if late hours show in the stats).
- `skills_2027` (the field name stays the same every year): 4 skills to learn next year, each tied to a goal the user stated.
- `postcard`: one signature moment, with date.
- `playbook`: 3 bets with a reason each, plus up to 3 things to keep and 3 to stop. Base them on goals the user stated.
- `closing`: two sentences in your own voice.

**The book is made to be shared. Keep out:** health, money amounts, family and relationship matters, job search or relocation, legal matters, names of private people or clients, and anything the user marked private.

Show a short draft (headline, builds, three bets) and ask "Anything to remove?" before you build. Skip this if the user said to just build.

## 5. Build the file

Write `book.json` (shape in `references/schema.md`).

Both variants use the same `book.json`. The pack picks its 5 cards from it by itself.

- **If you can run code:**
  `python3 scripts/build_book.py book.json --stats stats.json --out "<Vendor> and You <year> Wrapped.html"`
  For the pack, add `--variant pack` and end the file name with `Card Pack.html`.
  Leave out `--stats` when there is no stats file. The script trims long text so it fits.
- **If you cannot run code:** output the template exactly as it is: `assets/book.html` for the book,
  `assets/pack.html` for the pack. Replace only the JSON inside
  `<script type="application/json" id="book-data">`. Write `</` inside strings as `<\/`. Change nothing else.

## 6. Deliver it

- **Claude:** publish the HTML as an artifact. If you cannot, send the file.
- **ChatGPT:** attach the .html file for download. Also put the full HTML in one `html` code block so the user can switch it to Preview.
- **Gemini:** open Canvas with the full HTML so it previews. Mention Share & export.
- **Anything else:** give the user the file.

If the user asked for both, deliver both files.

Then tell the user in up to three short lines. Book: tap the cover to open, drop an export on the last page for exact numbers, "Save share card" makes a PNG. Pack: swipe across the top to tear it, tap each card to flip it, "Save share card" at the end.

More detail per vendor (memory, exports, output) is in `references/vendors.md`.
