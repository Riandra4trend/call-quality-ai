# Models

Nothing in this folder is committed except this file. The tests and the demo need no model: they use the fixture
recogniser. The optional real-recogniser path needs one small faster-whisper model:

| Model | Size | Source | Licence |
| --- | --- | --- | --- |
| `faster-whisper-tiny` | about 75 MB | `Systran/faster-whisper-tiny` on the Hugging Face Hub, the CTranslate2 conversion of OpenAI Whisper tiny | MIT |
| `faster-whisper-base` (optional) | about 145 MB | `Systran/faster-whisper-base` | MIT |

```
npm run asr:setup    # uv sync --extra asr: faster-whisper, CTranslate2, PyAV, tokenizers
npm run asr:model    # downloads faster-whisper-tiny into models/faster-whisper-tiny
npm run asr:sample   # runs it on a generated speech sample and prints what it heard
```

With the model in place, `ASR_ENGINE=faster-whisper npm run ingest -- path/to/call.wav` transcribes a real
recording, and the integration test marked `asr_model` stops being skipped.
