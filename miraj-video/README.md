# Miraj video

Everything is drawn by code: Canvas pages in `web/`, captured frame by frame by headless Chromium and encoded by ffmpeg.

- `data/video.yaml`: script (English | Bengali), colours, timings and verses. Edit the words here.
- `data/pronounce.yaml`: how Arabic names and terms are spoken.
- `web/engine.js`: text, light, glass cards, verse frame, subtitles. `web/world.js`: the 3D world (Kaaba, al-Aqsa, heavens, globe). `web/parts/pNN.js`: the scenes of each part.
- `tools/tts.py AUDIO [parts]`: narration, scene by scene (Kokoro voice; set `TTS_MODELS` to the model folder).
- `tools/timing.py AUDIO BUILD parts…`: finds when each subtitle is spoken; writes the timing file, sound and .srt of a part.
- `tools/render.js BUILD PART`: draws one part. Finished pieces are kept, so a stopped run goes on where it was.
- `tools/join.py BUILD OUT`: joins the 13 parts and their subtitles.
- `tools/script.py BUILD OUT.md`: script with times. `tools/thumb.js BUILD OUT.jpg`: thumbnail.
- `preview/`: part 1, voice samples. `final/`: script, subtitles, thumbnail.

A scene finds its moments by the spoken words (`cue`), so if a phrase in the script changes, change it in the scene file too.
