# Promo video

`docs/promo/SmallMart-Promo-1080p.mp4` (50 s, 1920×1080, with music and sound effects) is made from the app's own artwork and
screenshots. To make it again, for example after the app screens change:

```bash
cd app && npm ci && cd ..                                   # the page uses the app's font package
python3 tools/promo/music.py /tmp/music.wav                 # the soundtrack (100 bpm, synthesised)
mkdir -p /tmp/frames
node tools/promo/render.js "$PWD/tools/promo/promo.html" /tmp/frames 30   # 1,512 frames, about 10 minutes
ffmpeg -framerate 30 -i /tmp/frames/f%05d.jpg -i /tmp/music.wav -c:v libx264 -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart docs/promo/SmallMart-Promo-1080p.mp4
```

`render.js` needs Playwright with Chromium. The timeline is in `promo.html` (`render(t)`); scene times are at the
top of its script and line up with the music's beat (0.6 s).
