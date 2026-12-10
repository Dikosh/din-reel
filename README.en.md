# din-reel — short vertical videos, end to end

A Claude Code plugin that runs the whole path for a Reels/TikTok/Shorts clip for **any product**: topic from audience pains → word-anchored script → fact-check ∥ marketing review → text approval → ElevenLabs voice + HyperFrames animation → acceptance → sound design → Instagram publish (only after an explicit "yes") → stats review.

The quality bar lives in the process: a script linter, an 8-point scorecard gate (every score ≥ 7), source-backed fact-check, automatic render QA (stills, black frames, loudness), and a free draft mode that needs no API keys.

## Install
Needs Python ≥ 3.9, `ffmpeg`, Node ≥ 18.
```
/plugin marketplace add Dikosh/din-reel
/plugin install din-reel@din-reel
npx skills add heygen-com/hyperframes
```
Then in your project ask Claude: "set up din-reel" (runs `tools/doctor.py`, creates `.reels/BRAND.md` from a template). Then: "make a reel about <topic>".

Try it without any key: copy `examples/demo-mug` to `reels/demo-mug` and run `python3 tools/build.py reels/demo-mug --init --draft-voice`.

## Services (all optional beyond the draft)
ElevenLabs (voice), Epidemic Sound via the Higgsfield MCP or your own SFX pack (sound design; licence: one download = one track in one video), Instagram Graph API (publish + stats). Keys go to `.reels/.env`, never into chat.

The scripts' user-facing text and agent prompts are in Russian by default; set `lang` in `script.json` (`ru`, `en`, …) to change the speaking-rate table, draft voice and AI-tell patterns used by the linter.

MIT licence. See [CHANGELOG](CHANGELOG.md).
