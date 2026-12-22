# 10-Point Visual & Voice QA Checklist

Open ALL 8 rendered JPEGs via `view_file` and check every single item before showing a preview to the user:

1. **Zero Em-Dashes / En-Dashes:** Confirm `forbid_em_dash=True` passed on all 8 slides AND inspect the draft caption + alt text for zero `—` or `–`.
2. **2026 3:4 Profile-Grid Cover Check (Slide 1):** Headline is bold, readable as a tiny thumbnail, and keeps >= `70px` left/right margin (safe from Instagram's ~34px per-side 3:4 grid trim) and >= `90px` top/bottom margin.
3. **Top-Right Badge Clearance:** No critical word or callout chip sits in the top-right corner where Instagram renders its native `1/8` pill.
4. **Handwritten Kicker Clearance:** No `DkgHandwriting` descenders (`f`, `g`, `p`, `y`) touch serif headlines below, and Slide 8's `cta_kicker` sits strictly on **one single line**.
5. **Hand-Drawn Oval Clearance:** Circled punchline words (and their trailing punctuation like `.`) sit cleanly inside the `#C8E64C` SVG loop with breathing room on left and right.
6. **Arrow & Callout Alignment:** Every handwritten arrow points accurately at the intended object/prop in the illustration (not empty air or the wrong character).
7. **Zero AI Text Artifacts in Art:** Confirm none of the 6 generated illustrations leaked garbled AI letters, stray numbers, or watermarks.
8. **Footer Contrast:** `@chalshubham` (bottom-left) and `01 / 08`..`08 / 08` (bottom-right) are effortlessly readable on every single slide.
9. **Non-Repeating Layouts:** Confirm Slides 1 through 7 each look visually distinct (no consecutive repeated boxed cards or identical compositions).
10. **File Specs & Tests:** All 8 files are `1080x1350` baseline RGB JPEGs (`< 8 MB`, zero overflow), and `python3 -m unittest discover -s tests -v` passes before committing.
