#!/usr/bin/env python3
"""다연블로그 D-day 이미지 생성 (Asia/Seoul 기준). 사용: python3 render.py [YYYY-MM-DD]
결과: title.png (966x300 타이틀), widget.png (170x150 위젯, 2배 해상도)"""
import datetime as dt, os, re, subprocess, sys, tempfile, shutil
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
EXAM = dt.date(2027, 11, 18)
today = (dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1
         else dt.datetime.now(ZoneInfo("Asia/Seoul")).date())
n = (EXAM - today).days
label = f"-{n}" if n > 0 else ("-DAY" if n == 0 else f"+{-n}")
chrome = next(c for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c))
widget_3d = os.path.join(HERE, "days", f"D{label}.png")  # 미리 만들어 둔 실사형 3D 위젯 (3d/scene.py)
for tpl, out, w, h, scale in (("title_template.html", "title.png", 966, 300, 1),
                              ("widget_template.html", "widget.png", 170, 150, 2)):
    if out == "widget.png" and os.path.exists(widget_3d):
        shutil.copy(widget_3d, os.path.join(HERE, out))
        continue
    html = open(os.path.join(HERE, tpl), encoding="utf-8").read()
    html, k = re.subn(r"(<b>D</b>)[-+][0-9A-Z]+", lambda m: m.group(1) + label, html)
    assert k == 1, tpl
    with tempfile.TemporaryDirectory() as td:
        src, png = os.path.join(td, "t.html"), os.path.join(td, "t.png")
        open(src, "w", encoding="utf-8").write(html)
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                        "--virtual-time-budget=8000", f"--screenshot={png}", "file://" + src],
                       check=True, capture_output=True)
        shutil.copy(png, os.path.join(HERE, out))
print(today, f"D{label}")
