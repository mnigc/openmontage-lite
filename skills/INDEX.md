# OpenMontage Lite — Skill Index

Slim derivative of OpenMontage: only the skills for the three kept
pipelines (animated-explainer, hybrid, documentary-montage) and the
free/local tool chain are included. Repository rules live in
[`../AGENTS.md`](../AGENTS.md).

Tools are the single source of truth for capabilities — query the
registry at runtime instead of maintaining a hardcoded list:

```bash
python -c "from tools.tool_registry import registry; import json; registry.discover(); print(json.dumps(registry.capability_catalog(), indent=2))"
```

## Included skills

- `core/color-grading.md`
- `core/ffmpeg.md`
- `core/hyperframes.md`
- `core/remotion.md`
- `core/subtitle-sync.md`
- `core/whisperx.md`
- `creative/animation-pipeline.md`
- `creative/bg-remove-usage.md`
- `creative/broll-planning.md`
- `creative/data-visualization.md`
- `creative/diagram-gen-usage.md`
- `creative/enhancement-strategy.md`
- `creative/long-form.md`
- `creative/scene-detect-usage.md`
- `creative/short-form.md`
- `creative/sound-design.md`
- `creative/stock-sourcing-usage.md`
- `creative/storytelling.md`
- `creative/typography.md`
- `creative/upscale-usage.md`
- `creative/video-editing.md`
- `creative/video-stitching.md`
- `creative/video-understand-usage.md`
- `meta/animation-runtime-selector.md`
- `meta/bespoke-composition.md`
- `meta/capability-extension.md`
- `meta/checkpoint-protocol.md`
- `meta/creative-intake.md`
- `meta/onboarding.md`
- `meta/reviewer.md`
- `meta/skill-creator.md`
- `meta/taste-direction.md`
- `meta/video-reference-analyst.md`
- `meta/voice-performance-director.md`
- `pipelines/documentary-montage/asset-director.md`
- `pipelines/documentary-montage/compose-director.md`
- `pipelines/documentary-montage/edit-director.md`
- `pipelines/documentary-montage/executive-producer.md`
- `pipelines/documentary-montage/idea-director.md`
- `pipelines/documentary-montage/scene-director.md`
- `pipelines/explainer/asset-director.md`
- `pipelines/explainer/compose-director.md`
- `pipelines/explainer/edit-director.md`
- `pipelines/explainer/executive-producer.md`
- `pipelines/explainer/idea-director.md`
- `pipelines/explainer/proposal-director.md`
- `pipelines/explainer/publish-director.md`
- `pipelines/explainer/research-director.md`
- `pipelines/explainer/scene-director.md`
- `pipelines/explainer/script-director.md`
- `pipelines/hybrid/asset-director.md`
- `pipelines/hybrid/compose-director.md`
- `pipelines/hybrid/edit-director.md`
- `pipelines/hybrid/executive-producer.md`
- `pipelines/hybrid/idea-director.md`
- `pipelines/hybrid/publish-director.md`
- `pipelines/hybrid/scene-director.md`
- `pipelines/hybrid/script-director.md`
