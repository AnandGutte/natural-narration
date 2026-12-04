---
name: natural-narration
description: Write and revise natural spoken narration for documentaries, video voiceovers, explainers, and short-form scripts. Use to humanize stiff copy, choose a delivery style, preserve facts and pronunciation, or prepare and review authorized local text-to-speech (TTS).
license: CC-BY-4.0
metadata:
  author: Anand Gutte
  version: "1.0.0"
---

# Natural Narration

1. Identify the audience, facts and names to preserve, and the intended emotional progression. Choose a [writing profile](references/profiles.md). Keep delivery notes separate from the words to be spoken.
2. Write for the ear. Open with an observation, familiar question, or concrete example that earns the listener's attention. Alternate short reactions with complete explanations. Use punctuation and paragraph breaks at real turns in thought. Use hesitation only where it fits. Read the draft aloud when possible and flag unfamiliar pronunciations for review. Preserve factual meaning and uncertainty. Leave approved copy intact unless the user asks for a rewrite.
3. For writing requests, return the spoken draft first. Put any pronunciation flags, factual uncertainties, or delivery notes in a separate section when useful.
4. When the user requests local synthesis, follow [local generation](references/generation.md). Reuse an approved voice profile and verify authorization for the reference recording. Check model, backend, and memory availability. Write to a new private output path.
5. For a new voice or a substantial change in delivery, offer a short preview before a long render when approval is needed. Compare wording with the voice, model, speed, and seed fixed. Compare seeds on identical wording. Honor an existing approval.
6. For audio review, use the [listening checklist](references/listening.md). Report measured audio duration and generation time when available, validation limits, and the private output path to the authorized user. Preserve approved outputs.

Use the [video handoff guidance](references/integration.md) when integrating narration into a video workflow. Read the [before-and-after examples](references/examples.md) for documentary rewrites.

Get explicit authorization before downloading a model, using a remote synthesis service, sharing a voice reference, or publishing audio.

Adapted from [Local Voice Studio v0.2.0](https://github.com/AnandGutte/local-voice-studio/tree/v0.2.0/skills/natural-narration) by Anand Gutte, copyright (c) 2026, under [CC BY 4.0](LICENSE). This edition makes script editing standalone, generalizes the optional local synthesis workflow, and adds examples.
