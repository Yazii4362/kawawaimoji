#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build/og.html을 1200x630으로 렌더링해 img/og.png를 만든다."""
import os
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
    p = ctx.new_page()
    p.goto("file://" + os.path.join(BASE, "og.html"), wait_until="networkidle")
    p.evaluate("document.fonts.ready")
    p.wait_for_timeout(800)
    out = os.path.join(ROOT, "img", "og.png")
    p.screenshot(path=out, clip={"x": 0, "y": 0, "width": 1200, "height": 630})
    print("og.png written", os.path.getsize(out))
    b.close()
