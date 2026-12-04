# Optional local generation

Use this workflow when the user requests rendered audio. A local TTS engine, an installed model and supported backend, and an approved private output directory are prerequisites. Verify the engine's supported options, backend, model availability, available memory, and disk space. Use the user's established environment. Ask before installing packages, downloading a model, or using another machine or a remote service.

Reuse an approved local voice profile if available. For a new voice reference, confirm authorization to use the exact recording for this purpose before accessing or processing it. Keep the reference and profile outside the repository and shared or synced folders. Transfer private files only if explicitly authorized and by an approved channel. Keep pronunciation and delivery notes in a separate record. Edit the spoken copy or use supported pronunciation controls if needed.

## Local Voice Studio example

[Local Voice Studio v0.2.0](https://github.com/AnandGutte/local-voice-studio/tree/v0.2.0) is one optional engine. The source workflow used speaker-only Qwen3-TTS Base at default speed on Apple Silicon with Metal. Consult the engine's documentation for other backends.

Run this in a POSIX shell such as the default macOS shell on a machine with the engine and model already installed. Set `PRIVATE_DIR` to your private working directory. This example assumes that it contains the approved spoken text and a voice profile created with the engine's [sample profile](https://github.com/AnandGutte/local-voice-studio/blob/v0.2.0/configs/voice-profile.example.toml). Choose a fresh output filename for each run.

~~~sh
python -m local_voice_studio doctor
~~~

Once the preflight passes:

~~~sh
python -m local_voice_studio generate \
  --voice-profile "${PRIVATE_DIR:?Set PRIVATE_DIR to your private directory}/narrator.toml" \
  --text-file "$PRIVATE_DIR/spoken-script.txt" \
  --profile conversational --seed 42 --output "$PRIVATE_DIR/preview-01.wav"
~~~

If your existing engine environment uses PowerShell, set `$env:PRIVATE_DIR` to your private directory and use the equivalent command after the same preflight.

~~~powershell
if (-not $env:PRIVATE_DIR) { throw 'Set PRIVATE_DIR to your private directory' }
python -m local_voice_studio generate --voice-profile "$env:PRIVATE_DIR/narrator.toml" --text-file "$env:PRIVATE_DIR/spoken-script.txt" --profile conversational --seed 42 --output "$env:PRIVATE_DIR/preview-01.wav"
~~~

The CLI also accepts `--reference` with an authorized WAV in place of `--voice-profile`. The profile label records the writing approach. It applies no audio effects. Base cloning in this workflow relies on wording, punctuation, and rhythm for performance. When practical, render long narration continuously and review samples from the beginning, middle, and end.

Record available duration and generation time. Retain the approved text, voice settings, seed, and result locally. If the engine lacks seed control, document the limitation and keep the other settings fixed for comparisons.
