# Miraj video

- `data/video.yaml`: script, screen text, colours, timings and verses. The only file to edit.
- `data/pronounce.yaml`: how Arabic names and terms are spoken.
- `tools/tts.py`: makes the narration, scene by scene (Kokoro voice model; set `TTS_MODELS` to its folder).
- `tools/table.py`: makes the scene table from the script and the measured audio.
- `preview/`: scene table and voice samples for approval.
