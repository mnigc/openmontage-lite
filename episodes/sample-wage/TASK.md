# Task: sample-wage (60s pipeline validation on the owner's PC)

Goal: reproduce the 60-second sample episode on this machine with the
local 1.7B cloned voice, so it can be A/B-compared against the
reference render produced elsewhere with a 0.6B model.

## Inputs in this folder

- `script-and-storyboard.md` — final narration script (6 segments,
  291 Chinese characters) and the storyboard. **Do not rewrite the
  narration.** Segment boundaries stay as written.
- `assets-ledger.md` — footage sources and licences used in the
  reference render. Reuse the same clips if available locally;
  otherwise re-download from the listed sources or substitute
  equivalent free-licence footage and update the ledger.

## Rules

Follow `AGENTS.md` at the repository root. In particular: footage
must match the narration being spoken, licences are ledgered, generic
footage is never labelled as a specific country, big titles only for
the opening and the conclusion, and picture / audio / subtitles are
delivered as separate files as well as a burned-in version.

## Steps

1. Confirm `.env` sets `QWEN_TTS_HOME` to the local QwenTTS install.
   If `qwen_local_tts` reports unavailable, stop and report — do not
   silently fall back to Piper for this task.
2. Generate narration per segment with `qwen_local_tts`
   (x-vector mode, no sampling-parameter overrides). Keep one WAV per
   segment plus a concatenated full narration WAV.
3. Build the six visuals per the storyboard (title card, calculator
   footage, two mechanism diagrams, robot-line footage, conclusion
   card). Mechanism diagrams must render Chinese text correctly —
   check the output frames for tofu boxes before composing.
4. Compose at 1280x720 / 30fps with the hybrid pipeline tools.
   Music: free-licence track or local library, ducked under narration.
5. Subtitles: SRT timed to the actual segment WAV durations, plus a
   burned-in version.

## Deliverables (in `episodes/sample-wage/output/`, not committed)

- `sample-wage.mp4` (burned subtitles)
- `sample-wage-clean.mp4` (no subtitles)
- `subtitles.srt`, `narration.wav`
- `REPORT.md`: tools used per stage, any substitutions or blockers,
  narration duration and speaking rate, frame-check result.

Commit only `REPORT.md` and ledger updates back to the repository.
Media files stay local (see `.gitignore`).
