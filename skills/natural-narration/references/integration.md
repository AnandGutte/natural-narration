# Video workflow integration

Keep the source script, approved spoken text, delivery intent, synthesis options, and output report as distinct records. Pass the approved spoken text and supported options to the local engine. Resolve the voice profile and output path privately.

An integration can accept a text path, a local voice-profile reference, an output path, a profile label, and a seed when supported. Check that the resolved output path is a new file inside the approved private directory. Require a successful process exit and decodable audio. Return the generated audio path, measured duration, and generation time to the authorized user when available. Record listening approval separately from machine validation.

Add the narration to the video after listening approval and authorization to modify the video project. Preserve approved outputs and reuse them when the text and settings match. Keep voice data and private paths out of shared manifests. Use local voice processing for this workflow.
