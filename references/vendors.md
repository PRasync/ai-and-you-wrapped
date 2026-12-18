# What each AI app gives you (checked December 2026)

## Where the story comes from

| App | Memory | Past chats |
|---|---|---|
| Claude | Memory of the user, if turned on | Chat search and a chat list with timestamps, from inside a chat. Chats inside Projects are only visible from that Project. |
| ChatGPT | Saved memories plus "Reference chat history" | Recalls past chats. It has no tool that lists chats with timestamps. |
| Gemini | Memory under Personal Intelligence (renamed from "past chats" in March 2026) | Recalls past chats. It has no tool that lists chats with timestamps. |

## Where exact numbers come from: the export

| App | How to export | What arrives | File the skill reads |
|---|---|---|---|
| Claude | Settings, Privacy, Export data. Web or desktop app only. Email link expires in 24 hours. | Zip with conversations.json, users.json, projects.json, memories.json | `conversations.json`: `chat_messages[]` with `sender` (human/assistant), `created_at` ISO |
| ChatGPT | Settings, Data controls, Export data | Zip. Newer exports split chats into `conversations-000.json`, `-001` and so on. Memories are not included. | `mapping` tree per chat; `author.role`, `create_time` in Unix seconds |
| Gemini | takeout.google.com. Deselect all, tick My Activity, choose only Gemini Apps, set format to JSON. The plain "Gemini" box exports Gems only. | Zip with `Takeout/My Activity/Gemini Apps/MyActivity.json` | One entry per prompt and reply; `time` ISO; chat id in `titleUrl` (`/app/c/<id>`) |

If a user picked HTML in Takeout, ask them to export again with JSON.
Chats deleted, or made with Gemini activity turned off, are not in any export.

## Where the book shows up

| App | Skills | Output |
|---|---|---|
| Claude | Agent skills (SKILL.md folders) | Artifact: a private hosted page the user can share |
| ChatGPT | Agent skills: standalone in the desktop app, or inside plugins on web and mobile | Canvas was removed from current models in 2026. HTML goes in a code block, which has a Preview switch. Also attach the .html file. |
| Gemini | Skills replaced Gems from late 2026. Upload a folder or .zip with SKILL.md and its files. | Canvas previews HTML and can share a link |

## Sources

- Claude export: https://support.claude.com/en/articles/9450526-export-your-claude-data
- ChatGPT export: https://help.openai.com/en/articles/7260999-how-can-i-export-my-data-from-chatgpt
- ChatGPT memory: https://help.openai.com/en/articles/8590148
- ChatGPT skills: https://learn.chatgpt.com/docs/build-skills
- Gemini Takeout: https://support.google.com/gemini/answer/16920332
- Gemini memory: https://support.google.com/gemini/answer/16598469
- Gemini skills: https://support.google.com/gemini/answer/18560919
- Gemini Canvas: https://support.google.com/gemini/answer/16047321
- Export file shapes: https://portable-ai-memory.pages.dev/providers/google/
