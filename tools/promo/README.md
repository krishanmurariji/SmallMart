# Promo video

A 50-second promo (music and sound effects) made from the app's own artwork and screenshots, in four shapes. Each
shape has its own layout, not a crop: wide frames put the headline beside the phone, taller ones stack it above.

| Shape | Master (for social media) | Website cut | Shown on |
|---|---|---|---|
| 16:9 | `docs/promo/SmallMart-Promo-16x9.mp4` (1920×1080) | `app/public/landing/video/promo-16x9.mp4` (1600×900) | laptops, desktops, YouTube |
| 9:16 | `docs/promo/SmallMart-Promo-9x16.mp4` (1080×1920) | `promo-9x16.mp4` (720×1280) | phones, Reels, Shorts, WhatsApp Status |
| 4:5 | `docs/promo/SmallMart-Promo-4x5.mp4` (1080×1350) | `promo-4x5.mp4` (864×1080) | tablets held upright, Instagram feed |
| 1:1 | `docs/promo/SmallMart-Promo-1x1.mp4` (1080×1080) | `promo-1x1.mp4` (900×900) | near-square windows, feeds |

The website (`app/src/app/core/promo-film.ts`) picks the cut from the screen's shape, swaps it if the window changes
shape, and plays it muted only while it is on screen.

## Making it again

```bash
cd app && npm ci && cd ..                      # the page uses the app's font package
python3 tools/promo/music.py /tmp/music.wav    # soundtrack: 100 bpm, with the sound effects
mkdir -p /tmp/frames
# one shape at a time: page, output folder, width, height, then "render"
node tools/promo/render.js "$PWD/tools/promo/promo.html" /tmp/frames 1080 1920 render
ffmpeg -framerate 30 -i /tmp/frames/f%05d.jpg -i /tmp/music.wav -c:v libx264 -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart docs/promo/SmallMart-Promo-9x16.mp4
```

Each shape is 1,512 frames and takes 20 to 30 minutes. For the website cut, scale it down and cap the bitrate:
`-vf scale=720:1280 -crf 27 -maxrate 2200k -bufsize 4400k`. The timeline is `render(t)` in `promo.html`; scene times
line up with the music's beat (0.6 s), and the layout for each shape is the `L` object at the top of its script.
