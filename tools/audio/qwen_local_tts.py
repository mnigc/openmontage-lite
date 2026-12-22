"""Qwen3-TTS local voice-clone narration tool (x-vector mode).

This tool is part of the slim OpenMontage derivative. It does not bundle
any model weights and it never uploads reference audio anywhere: it
shells out to a *local* Qwen3-TTS batch script that the user already
has installed (for example a ``scripts/batch_tts.py`` inside a local
QwenTTS checkout) and lets that script own all sampling parameters.

Voice mode is fixed to x-vector (timbre-only cloning): the reference
recording supplies the voice identity, while rhythm and intonation are
left to the model. This tool deliberately exposes no temperature /
top-p / seed inputs and passes no sampling overrides to the batch
script, so a tuned local setup cannot be silently changed from here.

Configuration (environment variables, or the matching tool inputs):

- ``QWEN_TTS_HOME``: directory of the local QwenTTS checkout. The tool
  then runs ``<QWEN_TTS_HOME>/scripts/batch_tts.py``.
- ``QWEN_TTS_BATCH_SCRIPT``: explicit path to the batch script
  (overrides ``QWEN_TTS_HOME``).
- ``QWEN_TTS_PYTHON``: Python interpreter for the batch script
  (defaults to the current interpreter).
- ``QWEN_TTS_COMMAND``: full command template for setups whose batch
  script has a different CLI. Placeholders: ``{python}``,
  ``{script}``, ``{text_file}``, ``{output_path}``, ``{manifest_path}``,
  ``{output_dir}``. Example::

      QWEN_TTS_COMMAND="{python} {script} --manifest {manifest_path} --out-dir {output_dir}"

Without any of this configuration the tool reports itself unavailable
and ``execute`` returns a clear setup error instead of pretending to
generate audio.
"""

from __future__ import annotations

import os
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Optional

from tools.base_tool import (
    BaseTool,
    Determinism,
    ExecutionMode,
    ResourceProfile,
    RetryPolicy,
    ToolResult,
    ToolRuntime,
    ToolStability,
    ToolStatus,
    ToolTier,
)

_SETUP_HINT = (
    "Qwen local TTS is not configured. Point the tool at your local "
    "Qwen3-TTS batch script, for example:\n"
    "  QWEN_TTS_HOME=/path/to/QwenTTS   (expects scripts/batch_tts.py inside)\n"
    "or set QWEN_TTS_BATCH_SCRIPT / QWEN_TTS_COMMAND explicitly. "
    "See tools/audio/qwen_local_tts.py for the full contract. "
    "No audio was generated."
)


class QwenLocalTTS(BaseTool):
    name = "qwen_local_tts"
    version = "0.1.0"
    tier = ToolTier.VOICE
    capability = "tts"
    provider = "qwen_local"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.STOCHASTIC
    runtime = ToolRuntime.LOCAL

    dependencies = ["env:QWEN_TTS_HOME"]
    install_instructions = _SETUP_HINT
    agent_skills = ["text-to-speech"]

    capabilities = [
        "text_to_speech",
        "voice_cloning",
        "offline_generation",
    ]
    supports = {
        "voice_cloning": True,
        "multilingual": True,
        "offline": True,
        "native_audio": True,
    }
    best_for = [
        "Chinese narration in the user's own cloned voice (x-vector)",
        "privacy-sensitive local-only workflows",
    ]
    not_good_for = [
        "zero-setup use (requires a local Qwen3-TTS install)",
        "emotion/rhythm transfer from a reference performance",
    ]

    input_schema = {
        "type": "object",
        "properties": {
            "text": {
                "type": "string",
                "description": "Narration text for a single clip.",
            },
            "output_path": {
                "type": "string",
                "description": "Where the generated WAV should be written.",
            },
            "manifest_path": {
                "type": "string",
                "description": (
                    "Storyboard/voiceover manifest for batch generation "
                    "(alternative to text/output_path)."
                ),
            },
            "output_dir": {
                "type": "string",
                "description": "Output directory for batch generation.",
            },
            "qwen_tts_home": {
                "type": "string",
                "description": "Local QwenTTS checkout (overrides QWEN_TTS_HOME).",
            },
            "batch_script": {
                "type": "string",
                "description": "Batch script path (overrides QWEN_TTS_BATCH_SCRIPT).",
            },
            "python": {
                "type": "string",
                "description": "Python interpreter (overrides QWEN_TTS_PYTHON).",
            },
            "command_template": {
                "type": "string",
                "description": "Command template (overrides QWEN_TTS_COMMAND).",
            },
            "timeout_seconds": {"type": "integer", "default": 3600},
        },
    }

    resource_profile = ResourceProfile(
        cpu_cores=4, ram_mb=4096, vram_mb=8192, disk_mb=4096,
        network_required=False,
    )
    retry_policy = RetryPolicy(max_retries=0, retryable_errors=[])
    idempotency_key_fields = ["text", "manifest_path", "output_path", "output_dir"]
    side_effects = ["writes audio file(s) via the local QwenTTS batch script"]
    user_visible_verification = [
        "Listen to generated audio for voice identity and intelligibility"
    ]

    # ---- configuration resolution -------------------------------------

    def _batch_script(self, inputs: dict[str, Any]) -> Optional[Path]:
        explicit = inputs.get("batch_script") or os.environ.get(
            "QWEN_TTS_BATCH_SCRIPT"
        )
        if explicit:
            return Path(explicit)
        home = inputs.get("qwen_tts_home") or os.environ.get("QWEN_TTS_HOME")
        if home:
            return Path(home) / "scripts" / "batch_tts.py"
        return None

    def _command_template(self, inputs: dict[str, Any]) -> Optional[str]:
        return inputs.get("command_template") or os.environ.get("QWEN_TTS_COMMAND")

    def _is_configured(self, inputs: dict[str, Any]) -> bool:
        if self._command_template(inputs):
            return True
        script = self._batch_script(inputs)
        return script is not None and script.is_file()

    def get_status(self) -> ToolStatus:
        return (
            ToolStatus.AVAILABLE
            if self._is_configured({})
            else ToolStatus.UNAVAILABLE
        )

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    # ---- execution ------------------------------------------------------

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        if not self._is_configured(inputs):
            return ToolResult(success=False, error=_SETUP_HINT)
        if not inputs.get("text") and not inputs.get("manifest_path"):
            return ToolResult(
                success=False,
                error="Provide either 'text' (+ 'output_path') or "
                "'manifest_path' (+ 'output_dir').",
            )

        start = time.time()
        try:
            result = self._generate(inputs)
        except Exception as exc:  # subprocess errors, template errors, ...
            return ToolResult(
                success=False, error=f"Local Qwen TTS generation failed: {exc}"
            )
        result.duration_seconds = round(time.time() - start, 2)
        return result

    def _build_command(
        self, inputs: dict[str, Any], text_file: Optional[Path]
    ) -> list[str]:
        python = (
            inputs.get("python")
            or os.environ.get("QWEN_TTS_PYTHON")
            or sys.executable
        )
        script = self._batch_script(inputs)
        values = {
            "python": python,
            "script": str(script) if script else "",
            "text_file": str(text_file) if text_file else "",
            "output_path": inputs.get("output_path", ""),
            "manifest_path": inputs.get("manifest_path", ""),
            "output_dir": inputs.get("output_dir", ""),
        }
        template = self._command_template(inputs)
        if template:
            return shlex.split(template.format(**values))
        # Default contract with the local batch script. Note: no sampling
        # parameters are passed; the script's own tuned defaults (and its
        # x-vector voice setup) stay authoritative.
        cmd = [python, str(script)]
        if inputs.get("manifest_path"):
            cmd += ["--manifest", values["manifest_path"]]
            if values["output_dir"]:
                cmd += ["--output-dir", values["output_dir"]]
        else:
            cmd += [
                "--text-file", values["text_file"],
                "--output", values["output_path"],
            ]
        return cmd

    def _generate(self, inputs: dict[str, Any]) -> ToolResult:
        output_path = (
            Path(inputs["output_path"]) if inputs.get("output_path") else None
        )
        if output_path is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
        if inputs.get("output_dir"):
            Path(inputs["output_dir"]).mkdir(parents=True, exist_ok=True)

        text_file: Optional[Path] = None
        tmp: Optional[tempfile.NamedTemporaryFile] = None
        try:
            if inputs.get("text"):
                tmp = tempfile.NamedTemporaryFile(
                    "w", suffix=".txt", encoding="utf-8", delete=False
                )
                tmp.write(inputs["text"])
                tmp.close()
                text_file = Path(tmp.name)

            cmd = self._build_command(inputs, text_file)
            env = {
                **os.environ,
                "PYTHONIOENCODING": "utf-8",
                # Fixed voice mode: timbre-only (x-vector) cloning. The
                # batch script may read this; it is never overridden by
                # per-call inputs.
                "QWEN_TTS_VOICE_MODE": "x-vector",
            }
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=int(inputs.get("timeout_seconds", 3600)),
            )
        finally:
            if tmp is not None:
                Path(tmp.name).unlink(missing_ok=True)

        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout or "").strip()[-2000:]
            return ToolResult(
                success=False,
                error=f"QwenTTS batch script failed (exit {proc.returncode}): {tail}",
            )
        if output_path is not None and not output_path.exists():
            return ToolResult(
                success=False,
                error=(
                    "QwenTTS batch script exited 0 but produced no file at "
                    f"{output_path}. Check that its CLI matches the "
                    "documented contract, or set QWEN_TTS_COMMAND."
                ),
            )

        artifacts = [str(output_path)] if output_path is not None else []
        return ToolResult(
            success=True,
            data={
                "provider": self.provider,
                "voice_mode": "x-vector",
                "output": str(output_path) if output_path else None,
                "output_dir": inputs.get("output_dir"),
                "format": "wav",
            },
            artifacts=artifacts,
            model="qwen3-tts-local",
        )
