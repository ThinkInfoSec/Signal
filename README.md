# ThinkInfoSec Signal

A full-screen ambient display for cyber, world, and AI news. Stories rotate on their own, a related-topic graph sits beside the current story, and public-domain classical recordings play in the background.

Open the live page: https://thinkinfosec.github.io/Signal/

## Run it locally

Serve the folder. The page’s content security policy blocks `file://` loads.

```powershell
python -m http.server 8080
```

Then go to http://localhost:8080. Click or press any key to start. That first gesture starts the music and asks for fullscreen.

## Controls

| Key | Action |
| --- | --- |
| Space | Play or pause music |
| N | Next track |
| M | Mute |
| ← → | Previous or next story |
| 1 2 3 4 | All / Cyber / World / AI |
| Click | Open a story, or follow a topic |
| Esc | Stop following a topic |
| T | Dark or light theme |
| F | Fullscreen |
| H | Show or hide this list |

## News

The screen re-reads `news.json` every five minutes. While this PC is on, a scheduled task runs `scripts/publish_news.ps1` every 30 minutes, rebuilds that file from the publisher feeds, and publishes it when the headlines changed. The footer time is when the snapshot was built.

`cat` is `cyber`, `geo`, or `ai`. `ts` is Unix time in milliseconds. Titles and summaries are plain text, capped before they are shown.

The AI lane is releases, research, models, and the business around them. It reads OpenAI, Google DeepMind, the Google AI blog, NVIDIA, and Hugging Face for what labs ship and what is in development, plus Ars Technica for independent reporting. Anthropic does not publish a feed; those newsrooms cover it. Signal only reads sources a reader can open without a subscription, so paywalled feeds (Financial Times, MIT Technology Review) are left out.

Each item may carry an `insight` object: `core` (the core message in one sentence) and `ai`, `cyber`, `geo` (the implication for AI, cyber security, and geopolitics / hybrid war; empty when there is none). `scripts/insights.py` writes these with Claude in one batched call per run, only for headlines it has not seen, and caches them by link in `insight-cache.json`. It needs the `ANTHROPIC_API_KEY` repository secret; without it, items ship without insights.

## Fonts and music

Inter and Space Mono are stored under `fonts/` under the SIL Open Font License (`fonts/Inter-OFL.txt`, `fonts/SpaceMono-OFL.txt`). The recordings are public-domain Musopen performances stored under `audio/`.

## Headers

GitHub Pages serves the page with the policy in `index.html`. That policy keeps scripts, styles, fonts, pictures, audio, and news on this origin. The page also clears itself when it is loaded inside a frame.

`worker/index.js` is the same site with the framing rule sent as a response header, which a meta tag cannot do. From this folder:

```powershell
npx wrangler deploy
```
