# OpenMontage Lite

A slim, free/local-only derivative of
[OpenMontage](https://github.com/OpenMontageInc/OpenMontage) — the
agent-orchestrated video production system. OpenMontage Lite keeps the
pipeline skeleton (research → proposal → script → scene plan → assets →
edit → compose, with human approval gates) and strips everything that
needs a paid API, leaving a tool chain that runs entirely on your own
machine and free stock libraries.

Licensed under **AGPL-3.0**, same as upstream (see [`LICENSE`](LICENSE)).
This is a derivative work: pipeline definitions, tool interfaces,
skills and the Remotion composer originate from OpenMontage; the
selection, removals and additions below are this fork's changes.
Upstream remains the place for the full 13-pipeline system and hosted
provider integrations.

## What is kept

**Pipelines (3 of 13)**

- `animated-explainer` — mechanism/chart-led explainer videos
- `hybrid` — real footage plus mechanism/support layers
- `documentary-montage` — footage-led montage

**Free/local tools only**

- Voice: Piper offline TTS (zero-setup fallback) and a local
  Qwen3-TTS voice-clone tool (`tools/audio/qwen_local_tts.py`,
  x-vector timbre-only mode) that shells out to your own local
  QwenTTS batch script — reference audio never leaves the machine.
- Music: local music library, Pixabay/Freesound free libraries, and
  local ComfyUI music generation (e.g. ACE-Step workflows).
- Footage/images: open stock sources (Archive.org, NASA, Wikimedia
  Commons, Openverse, ESA, JAXA, NOAA, LOC, NARA, Mixkit, Coverr,
  Dareful, Pond5 public domain) plus Pexels/Pixabay/Unsplash/Videvo
  with free developer keys; semantic clip search and corpus building.
- Graphics: diagram/code-snippet/math animation generators, local
  diffusion and ComfyUI image generation.
- Compose: Remotion composer (`remotion-composer/`, source only),
  HyperFrames compose, FFmpeg stitch/trim/silence-cut/reframe,
  subtitle generation, audio mixing/enhancement, colour grade,
  background removal and local upscale.
- Analysis: transcription, scene detection, frame sampling, audio
  probing/energy, composition validation, visual QA.
- The `lib/` orchestration helpers, artifact/pipeline JSON schemas,
  style playbooks, and the skills for the three kept pipelines.

## What is removed

- The other 10 pipelines (animation, avatar-spokesperson,
  character-animation, cinematic, clip-factory, localization-dub,
  podcast-repurpose, screen-demo, talking-head, framework-smoke) and
  their skills.
- **All paid-API provider tools**: hosted TTS (ElevenLabs, OpenAI,
  Azure, Cartesia, Doubao, DashScope, Fish Audio, Gemini, Google,
  Grok, HeyGen, Inworld, Kling, MAI, MiniCut, Mistral), hosted music
  (Suno, ElevenLabs Music, Google Lyria), hosted image generation
  (FLUX/BFL, Ideogram, Imagen, Recraft, Seedream, etc.), hosted video
  generation (Kling, Veo, Sora, Runway, Pika, Vidu, Seedance,
  MiniMax, Jimeng, Hunyuan cloud, Atlas, fal/Replicate routes, …),
  avatar/lip-sync/character tools, 3D world tools (Blender/Three.js/
  Meshy), screen capture, and the provider pricing/jobs/contracts
  infrastructure that only existed to bill those APIs.
- Bundled binary assets (demo footage, font files), the Backlot board
  server, ink-theater, translated READMEs, and the upstream test
  suite. Font licence texts are kept; see
  `remotion-composer/src/lib/localFonts.ts` for the system-font
  fallback and how to restore bundled fonts.

Pipeline definitions were updated accordingly (e.g. the removed
`music_gen` tool is replaced by `music_library` + `comfyui_music`),
and selectors auto-discover whatever providers exist, so no registry
edits were needed.

## Quick start

Requirements:

- Python 3.10+ (`.python-version` pins 3.11)
- FFmpeg (with `ffprobe`) on PATH
- Node.js `^22.23.4 || ^24.22.1 || ^26.12.1` for the Remotion
  composer (see `remotion-composer/package.json` engines); only
  needed when rendering through Remotion
- Optional: a local ComfyUI server for local image/video/music
  generation; a local Qwen3-TTS install for cloned narration

```bash
pip install -r requirements.txt
cp .env.example .env   # optional free keys; zero-key works

# sanity check: discover the bundled tools
python -c "from tools.tool_registry import ToolRegistry; r = ToolRegistry(); print(len(r.discover('tools')), 'tools')"
```

Then open this repository inside your coding agent of choice and ask
for a video; the agent follows `AGENTS.md`, picks one of the three
pipelines in `pipeline_defs/`, and drives the tools stage by stage
with approval gates.

### Narration options

- **Piper** (default fallback): `pip install piper-tts`, download a
  voice model, done — fully offline, generic voice.
- **Your own cloned voice**: install Qwen3-TTS locally with a batch
  script, then set `QWEN_TTS_HOME` in `.env` (see `.env.example` and
  the contract documented in `tools/audio/qwen_local_tts.py`). The
  tool runs in x-vector mode and never overrides your batch script's
  sampling parameters. Unconfigured, it reports unavailable instead
  of faking audio.

## Rules of the house

See [`AGENTS.md`](AGENTS.md): footage must match the narration being
spoken, licences are checked and ledgered, generic footage is never
mislabelled as a specific place, big titles are rationed, picture /
audio / subtitles stay separable for human re-editing, and no paid
APIs or binaries enter the repo.

## Licence

AGPL-3.0. If you run a modified version as a network service, the
AGPL requires offering its source to users of that service. Original
project: https://github.com/OpenMontageInc/OpenMontage
