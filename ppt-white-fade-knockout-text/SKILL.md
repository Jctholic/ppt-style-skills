---
name: ppt-white-fade-knockout-text
description: >-
  Use when the user wants a PPT slide with a side white gradient mask and big
  knockout text that shows the photo through it (熙熙PPT 夏至 tutorial).
---
# 夏至｜白色渐变镂空字

**封面**
Reference build: /workspace/tut19/src/a1/s04.py.
1. Busy, edge-to-edge photo as slide background (p:bg blipFill); avoid images with printed text.
2. Full rect gradFill ang 180° (right→left): white α100 at 28%, α0 at 100%, so one side is solid white.
3. Big calligraphy characters + spaced English word merged into one glyph-outline custGeom (= 组合 then 相交), `useBgFill="1"`, faint coloured shadow.
4. Body 24pt serif on the white side with a thin divider.
