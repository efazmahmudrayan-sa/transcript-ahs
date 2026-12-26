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

## Sound bed and recitation
- `tools/music.py SECONDS OUT.wav` computes a choir-like hum (no instruments, no samples). `tools/join.py` lowers it under speech and stops it during verses. Both need numpy, scipy and soundfile.
- Put recitations in `data/recitation/` as `17-1.mp3`, `33-46.mp3`, `108-1.mp3`, `51-56.mp3`, `108-2.mp3` before running `tools/timing.py`. The folder is not committed. Without a file, the verse is shown in silence.

## Upright reels (1080x1920)
`data/reels.json` lists the ten reels and the scenes they use. `tools/reel.js BUILD OUT N` renders the picture (`web/reel.js` sets the scenes out for a phone), then `tools/reel_sound.py BUILD OUT N` adds the voice and the music named in `data/reels.json`. The music files go in `data/music/`, which is not committed.

## Music under the film
`data/film_music.json` says which file from `data/music/` plays under which part. `join.py` uses it when every file is there, and otherwise falls back to the computed hum. Either way it is silent during verses.
