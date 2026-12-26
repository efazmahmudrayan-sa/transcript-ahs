# Miraj video

- `data/video.yaml`: script, screen text, colours, timings and verses. The only file to edit.
- `data/pronounce.yaml`: how Arabic names and terms are spoken.
- `tools/tts.py`: makes the narration, scene by scene (Kokoro voice model; set `TTS_MODELS` to its folder).
- `tools/table.py`: makes the scene table from the script and the measured audio.
- `preview/`: scene table and voice samples for approval.
- `tools/timing.py`: measures when each subtitle is spoken, writes the timing file, audio and .srt for a part.
- `tools/render.js`: draws a part frame by frame (`web/`) and joins it with its audio. Finished chunks are kept if a run stops.

Order: `tts.py AUDIO 1` → `timing.py AUDIO BUILD 1` → `node render.js BUILD 1`
