# Rendering audio locally

Use this when the user asks for rendered audio. You need a working TTS engine, a voice the user is authorized to use, and a private output folder.

1. **Check the setup.** Confirm the engine, model, backend, memory, and disk space, and which options the engine really supports. Use what's already installed. Ask before installing packages, downloading a model, or using another machine or a remote service.
2. **Check the voice.** Reuse an approved voice profile if there is one. For a new reference, confirm that the user is authorized to use that exact recording for this purpose before opening it. Keep recordings and profiles outside the repository and away from shared or synced folders. Transfer them only with explicit authorization and through an approved channel.
3. **Prepare the text.** Follow [speech](speech.md). Keep the approved words in one file and the delivery notes in another.
4. **Preview.** For a new voice or a real change in delivery, offer a short sample that includes the hardest names and figures. Skip this if the user has already approved the sound.
5. **Render.** Use a new filename every time. Render long narration in one pass when the engine allows it, then check the beginning, middle, and end with the [listening checklist](listening.md).
6. **Report.** Give the authorized user the measured duration, the generation time, what was and wasn't checked, and the private path. Keep the text, voice settings, seed, and result together locally. If the engine has no seed control, say so, and hold everything else fixed when comparing takes.

## With Local Voice Studio

If Local Voice Studio v0.2.0 is already installed, replace `PRIVATE_DIR` with your private folder and run:

~~~sh
python -m local_voice_studio doctor
python -m local_voice_studio generate --voice-profile PRIVATE_DIR/narrator.toml --text-file PRIVATE_DIR/spoken-script.txt --profile conversational --seed 42 --output PRIVATE_DIR/preview-01.wav
~~~

`--reference` accepts an authorized WAV in place of `--voice-profile`. `--profile` only labels the writing approach and adds no audio effect. With base voice cloning, wording and punctuation are what shape the performance.
