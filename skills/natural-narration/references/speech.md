# Speech

For scripts a synthetic voice will read, or any script full of figures, abbreviations, and names.

## Keep the words separate

- **Script:** only the words to be spoken. It should work with any engine, and any person.
- **Delivery sheet:** everything else, keyed to how the line starts.

| Line | Delivery | Say |
|---|---|---|
| "It was a hundred and twenty metres" | leave a pause before it, no extra weight | |
| "The wives and children would get off" | light, matter-of-fact | Vaxholm: VAKS-holm (to confirm) |

If an engine needs markup, make a copy for that engine. Tags that one obeys, another reads out.

## Write what should be heard

Engines expand figures and symbols differently, sometimes between versions of the same model. Words are safest.

| Written | Spoken |
|---|---|
| 1628, the year | sixteen twenty-eight |
| 1,628, a count | one thousand, six hundred and twenty-eight |
| 24/04/1961 | the twenty-fourth of April, nineteen sixty-one (settle day and month order first) |
| 9:03 | three minutes past nine |
| €3.25m | three and a quarter million euros |
| 1987-89 | nineteen eighty-seven to nineteen eighty-nine |
| 80 km/h, 40 °C | eighty kilometres an hour, forty degrees Celsius |
| Gustav II, No. 4, St John's Rd | Gustav the Second, number four, Saint John's Road |
| NATO, FBI | Nato, said as a word, or F-B-I, said as letters. Use the full name if listeners may not know it |
| approx., vs., e.g. | about, against, for example |
| ext. 2075 | extension two zero seven five |
| example.com/start | point to where it's written, unless they must hear it |

- Match the listener's English: "the tenth of August" or "August tenth", "a hundred and twenty" or "one hundred twenty".
- Keep figures exact. If one is only there for scale, you can round it, keep "about", and say so in the notes.
- Too many figures to follow by ear? Say the one that matters and compare it to something. The rest can go on screen, if the user agrees.
- Never guess how a name is said. Look it up, or put your best attempt in the notes as a question. If the script is going straight into an engine that takes only plain text, respell the hard names in the script itself and give the real spellings in the notes.
- Watch words with two readings, such as read, lead, live, wind, wound, tear, close, and minute. Reword the line so that only one fits.

## Breath and punctuation

- A comma is a small lift, a full stop is a landing, and a paragraph break is the longest rest you can count on. Dashes, ellipses, capitals, and italics are read differently from engine to engine, so don't hang timing on them.
- Give long sentences a natural place to breathe.
- Test the hardest paragraph first, the one with the names and figures.

## What engines accept

Check the documentation for the exact model, because support changes between versions. Checked December 2026:

| Control | Where it works |
|---|---|
| SSML, for pauses, dates, and phonemes | [Google Cloud](https://docs.cloud.google.com/text-to-speech/docs/ssml), [Azure](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup), and [Amazon Polly](https://docs.aws.amazon.com/polly/latest/dg/supportedtags.html), with differences by voice. [ElevenLabs](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices) takes `<break>` on v2 models but not on v3 or v4 |
| Phonemes in the text | [Kokoro](https://github.com/hexgrad/kokoro) as `[word](/phonemes/)`, [Piper](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md) as `[[ phonemes ]]` |
| Bracketed sounds such as `[laugh]` | [Chatterbox Turbo](https://github.com/resemble-ai/chatterbox) |
| A separate style instruction | [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) CustomVoice and VoiceDesign, [OpenAI](https://platform.openai.com/docs/guides/text-to-speech) |
| Only the text and a reference voice | many cloning models, where wording and punctuation are all you have |
