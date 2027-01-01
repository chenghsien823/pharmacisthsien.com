# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools[woff]", "pillow"]
# ///
"""網頁文字改過之後執行一次：uv run tools/update_assets.py
1. 從三個網頁收集用到的字，把 jf open 粉圓精簡成 fonts/hch-round.woff2
2. 重新產生分享到 LINE、FB 時的預覽圖 images/share.jpg
粉圓體授權（OFL）保留原字型名稱，精簡版必須改名，所以叫 HCH Round。
"""
import html, re
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

SITE = Path(__file__).resolve().parent.parent
FONT = Path(__file__).resolve().parent / "font/jf-openhuninn-1.1.ttf"

text = "".join(html.unescape(re.sub(r"<[^>]+>", "", p.read_text(encoding="utf-8"))) for p in SITE.glob("*.html"))
chars = {c for c in text if ord(c) >= 32} | {chr(c) for c in range(32, 127)}
font = TTFont(FONT)
missing = sorted(c for c in chars if ord(c) not in font.getBestCmap() and not c.isspace())
opt = subset.Options(flavor="woff2", layout_features=["*"], name_IDs=[0, 1, 2, 3, 4, 5, 6, 13, 14])
sub = subset.Subsetter(opt)
sub.populate(unicodes=[ord(c) for c in chars])
sub.subset(font)
for rec in font["name"].names:
    if rec.nameID in (1, 3, 4):
        rec.string = "HCH Round"
    elif rec.nameID == 6:
        rec.string = "HCHRound"
font.flavor = "woff2"
out = SITE / "fonts/hch-round.woff2"
font.save(out)
print(f"字型：{len(chars)} 字，{out.stat().st_size // 1024} KB；粉圓體沒有的字：{missing or '無'}")

img = Image.new("RGB", (1200, 630), "#1E2B52")
photo = Image.open(SITE / "images/portrait-900.jpg").convert("RGB")
photo = photo.resize((534, round(photo.height * 534 / photo.width)), Image.LANCZOS)
img.paste(photo.crop((0, 0, 500, 630)), (700, 0))
d = ImageDraw.Draw(img)
f = lambda s: ImageFont.truetype(str(FONT), s)
white, apricot = "#FFFFFF", "#F4B081"
d.text((72, 150), "洪正憲", font=f(136), fill=white)
d.text((500, 226), "藥師", font=f(56), fill=white)
d.text((76, 330), "真實世界研究與 TriNetX", font=f(40), fill=white)
d.text((76, 386), "民眾與企業用藥安全", font=f(40), fill=white)
d.text((76, 442), "AI 協作教學與研究", font=f(40), fill=white)
d.text((76, 524), "演講與課程邀約", font=f(32), fill=apricot)
img.save(SITE / "images/share.jpg", quality=88, optimize=True)
print("分享圖：images/share.jpg")
