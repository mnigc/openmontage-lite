# AGENTS.md — OpenMontage Lite

Instructions for any coding/production agent working in this repository.
This is a slim, free/local-only derivative of
[OpenMontage](https://github.com/OpenMontageInc/OpenMontage)
(AGPL-3.0; see `LICENSE` and `README.md` for provenance).

## What this repo is

An agent-orchestrated video production pipeline. Three pipelines only:

- `pipeline_defs/animated-explainer.yaml` — mechanism/chart-led explainers
- `pipeline_defs/hybrid.yaml` — real footage + mechanism/support layers
- `pipeline_defs/documentary-montage.yaml` — footage-led montage

Stages run research → proposal → script → scene plan → assets → edit →
compose, with human approval gates. Tools live in `tools/` and are
auto-discovered by `tools/tool_registry.py`; adding a tool means adding
one `BaseTool` subclass file, no registry edits.

## Hard rules

1. **Free first, no paid APIs.** Do not add tools that require a paid
   API key (hosted TTS, hosted video/image/music generation, etc.).
   Free developer keys for stock libraries (Pexels, Pixabay, Unsplash,
   Freesound) are acceptable and must stay optional: the pipeline must
   still run with zero keys. Local models (Piper, Qwen3-TTS, ComfyUI,
   local diffusion) are the preferred generation path.
2. **Footage must match the narration at that moment.** Every real
   clip or visual element must correspond semantically to the exact
   line being spoken. Reference screenshots and sample reels are
   examples of element *types*, never a shopping list to force in.
   If no footage genuinely matches, keep mechanism animation /
   charts instead of inserting generic decorative footage.
3. **Check licensing, keep a ledger.** Real footage/images/music must
   come from sources whose licence permits the intended use, and each
   asset must be recorded (source, URL/ID, licence, date fetched) in
   the project's asset manifest/ledger. Frame-check clips for logos,
   plates and recognisable faces before use.
4. **Never mislabel generic footage.** Stock or foreign footage must
   not be captioned or implied to be a specific country, city, company
   or event it does not actually show.
5. **Big titles are rationed.** Full-screen title cards only for the
   opening, chapter breaks and key conclusions — not on every shot.
   A video where every scene is a title page reads as a slide deck.
   Prefer continuous scenes whose elements grow/move in place, with
   animation anchored to spoken words rather than fixed timers.
6. **Separable delivery.** Picture, narration audio and subtitles
   must be deliverable as separate tracks/files (clean picture +
   WAV + SRT) so a human can re-edit in DaVinci/Premiere. Burned-in
   subtitles are an extra export, never the only output.
7. **Voice stays local.** Voice cloning runs locally
   (`tools/audio/qwen_local_tts.py`, x-vector timbre-only mode).
   Reference recordings are never uploaded to third-party services,
   and the tool must not override the local batch script's sampling
   parameters. Piper is the zero-setup fallback voice.
8. **No fabricated data.** Numbers, dates and quotes in scripts and
   charts must come from checked sources; mark anything unverified
   as such instead of inventing precision. Never AI-generate
   substitutes for real documents, data or evidence.
9. **No binaries in git.** No model weights, fonts, footage, renders
   or audio in the repository (see `.gitignore`). Ship source,
   schemas, pipeline definitions and docs only.
10. **No personal data in the repo.** No absolute home paths, account
    names, tokens or machine-specific settings in committed files;
    machine specifics belong in `.env` / local config (see
    `.env.example` and `config.yaml` placeholders).

## Working conventions

- Keep the tool surface small: prefer extending an existing free/local
  tool over adding a new provider file.
- New tools follow the `tools/audio/piper_tts.py` shape: capability,
  provider, honest `get_status()` (unavailable when unconfigured —
  never fake success), `estimate_cost()` returning `0.0` for local
  tools, and clear setup instructions in the error path.
- Pipeline YAMLs may only reference tools that exist in `tools/`.
  If you remove a tool, update every pipeline/skill reference in the
  same change.
- Verify before claiming done: `python -m compileall tools lib`,
  registry discovery import test, and a file/size sanity check.
