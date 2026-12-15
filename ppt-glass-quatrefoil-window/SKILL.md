---
name: ppt-glass-quatrefoil-window
description: >-
  Use when the user wants a PPT slide with a glass-effect background, rice-paper
  band and a sharp quatrefoil window using slide-background fill (熙熙PPT 非遗之美
  tutorial).
---
# 非遗之美｜玻璃四叶花窗

**封面**
Reference build: /workspace/tut19/src/s17.py.
1. Sharp photo as slide background; full-slide copy on top with glass baked in OpenCV (two remap passes, small cells 8px/3px, slight highlights, 1.2px blur).
2. Rice-paper picture band ~3.6in tall with shadow.
3. Quatrefoil = union of two stadiums; outline r = max(r1,r2) over 720 points as one custGeom; `useBgFill="1"`, 5pt dark-red line; 1.06x copy no fill 1.5pt line.
4. Calligraphy title PNG, 24pt subtitle.
