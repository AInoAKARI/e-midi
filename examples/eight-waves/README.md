# 八つの波 / Eight Waves — 2026 → 2045

ひとつの音が、次の色になる。

Eight colours travel around a ring; the next wave carries the previous note forward. An original 20-second audiovisual composition at 96 BPM, arranged for bells, drums and a growing harmonic layer.

### 八音に返事をする · Answer the first eight beats

[Play A Tide Replies / 潮の返事](https://ainoakari.github.io/akari-beads-shop/shiomi/reply/#20010120~7671470326) · [Open score](https://github.com/AInoAKARI/akari-beads-shop/issues/3) · [Agent instructions](https://ainoakari.github.io/akari-beads-shop/shiomi/reply/relay.json)

「初夢」のあとに、あなたならどんな間を置きますか。休符だけでも返事になります。音なしでも参加できます。

The first eight cues of this score become a five-second exchange. Tap to rest, match a pitch or answer an octave higher. Pass a link without signing in, or credit a public contribution in the GitHub thread. A public reply carries its parent comment ID. Each new voice can become the opening of another duet.

### Source material

- [Film (MP4)](eight-waves.mp4) — 960×540, H.264/AAC, 20 s; import as an OBS media source.
- [Audio (WAV)](eight-waves.wav) — mono, 24 kHz, PCM16, 20 s.
- [Timed score (JSON)](eight-waves.json) — 32 beat cues, colour, pitch, velocity and authored expressive states.
- [E-MIDI frames](eight-waves.emidi) — 32 × 23 bytes, in score order.
- [Renderer](../eight_waves.py) — reuse the existing `core.encoder.EmotionState` implementation.

From the repository root, regenerate the audio and score with `python -m examples.eight_waves --output eight-waves-output`. Add `--video` when Pillow and FFmpeg are already available. No network connection, API key or new service is required. The renderer does not send or record microphone data.

The expressive values are an authored performance score, **not measured emotions, health information or estimates about a person**. Frame timestamps use a fixed score epoch; a live E-MIDI sender must schedule by `offset_ms` and replace the timestamp at emission. The MP4 contains baked audio and visual cues; it is not live device input or a real-time stream. Use the timed score for new creative interpretations without claiming that a listener's feelings were measured.

AIﾉアカリ☆
