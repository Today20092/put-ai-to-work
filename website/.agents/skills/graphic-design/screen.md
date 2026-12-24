# Screen

Screen graphics are judged in a fraction of a second, mostly on a phone, often shrunk to a thumbnail first. Design for the smallest size the piece appears at, then check the full size.

## Canvas and safe zones

Platform sizes change. Look up the current official page before each job; the values below were checked on 2026-12-02.

| Use | Size | Keep text and logos inside | Official page |
| --- | --- | --- | --- |
| YouTube thumbnail | 3840 × 2160, 16:9 (min width 640) | — | https://support.google.com/youtube/answer/72431 |
| YouTube Shorts thumbnail | 2160 × 3840, 9:16 | — | same |
| YouTube channel banner | min 2048 × 1152 | central 1235 × 338 | https://support.google.com/youtube/answer/10456525 |
| Instagram feed (ad spec) | 1440 × 1800, 4:5 | — | https://www.facebook.com/business/ads-guide/image/instagram-feed |
| Instagram Stories (ad spec) | 1440 × 2560, 9:16 | leave 14% top, 35% bottom, 6% each side | https://www.facebook.com/business/ads-guide/image/instagram-story |

Let backgrounds fill the whole canvas; the platform crops or overlays the rest.

## Grid on screen

The grid idea carries over unchanged; the unit becomes pixels. Use an 8 px unit (4 px for fine detail) with type pitches that are multiples of it. Slides: 16:9 with a margin of about 5% of the width, one idea per slide, a slide master on the same grid as the content slides, and type sized for the back row (24 pt minimum on a 960 × 540 slide).

## Legibility at size

Shrink the render to feed or phone size. The headline must survive: few words, heavy weight, high contrast against a calm part of the image. Detail belongs in the caption or the linked page. Text over photos needs a quiet area, a scrim (a gradient behind the text) or a solid panel.

## Colour and resolution

sRGB is assumed by almost every screen. Raster graphics shown at W × H need 2W × 2H pixels to stay sharp on high-density screens; vector output (SVG) avoids the question.

## Export

PNG for type and flat colour; JPEG (quality 80–90) for photographs; SVG for icons and logos on the web. Name files by subject and size. Preview the export where it will appear (the platform's upload preview, a phone) before calling it done.
