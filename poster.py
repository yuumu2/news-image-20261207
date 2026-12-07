"""Render the Monday early edition."""

from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SIZE = 1024
PAPER = "#f4eddf"
NAVY = "#111d2c"
INK = "#152338"
RED = "#b03024"
RULE = "#8a7f68"
WHITE = "#fff9ee"
FONTS = Path("/usr/share/fonts/truetype/dejavu")
OUTPUT = Path(__file__).resolve().with_name("entry_image.jpg")

DECK = "A Monday of diplomacy and reckoning: the UN's rights council takes up the Rohingya in Geneva, two European leaders come to Beijing, and Dubai opens the world's biggest tech show."
SCOPE = "10 STORIES · 6 REGIONS · 7 FIELDS · EARLY EDITION · Monday, as far as Monday morning had reached"
NUMBERS = (
    ("40th", "HRC special session on the Rohingya"),
    ("73", "observer States backed the call"),
    ("9th", "China-Germany strategic dialogue"),
    ("3 days", "Tusk's China visit (7-9 Dec)"),
    ("25th", "ICC states-parties session, final day"),
    ("85th", "anniversary of Pearl Harbor"),
)
LEADS = (
    ("EUROPE/ASIA · HUMAN RIGHTS", "OFFICIAL",
     "UN Human Rights Council holds a special session on the Rohingya in Geneva",
     "40th special session follows the ICJ's 19 Nov ruling that Myanmar breached the Genocide Convention.",
     "OHCHR - Palais des Nations, Mon 7 Dec"),
    ("ASIA/EUROPE · DIPLOMACY", "OFFICIAL",
     "Poland's Prime Minister Tusk begins an official visit to China",
     "Three-day visit at Premier Li Qiang's invitation; he will meet President Xi Jinping.",
     "Chinese Foreign Ministry - visit 7-9 Dec"),
    ("ASIA/EUROPE · DIPLOMACY", "OFFICIAL",
     "Germany's foreign minister Wadephul visits China for the 9th strategic dialogue",
     "Ninth China-Germany Strategic Dialogue on Diplomacy and Security, held on Dec 7 with Wang Yi.",
     "Chinese Foreign Ministry - Mon 7 Dec"),
    ("MIDDLE EAST · TECHNOLOGY", "REPORTED",
     "GITEX Global 2026 opens in Dubai",
     "Billed as the world's largest tech show; for the first time most of it leaves the World Trade Centre.",
     "GITEX organiser - opens Mon 7 Dec"),
    ("OCEANIA · SAFETY/ENVIRONMENT", "OFFICIAL",
     "New Zealand launches a landslide warning-signs campaign",
     "NEMA chief Dave Gawn: knowing the signs and trusting your instincts could save lives.",
     "Earth Sciences NZ - launches 7 Dec"),
    ("OCEANIA · POLICY/IMMIGRATION", "REPORTED",
     "Immigration New Zealand closes a golden-visa loophole",
     "A small gap in the golden visa rules is closed so people with unsavoury pasts are not eligible.",
     "NZ Herald - Monday 7 Dec headlines"),
)
BRIEFS = (
    ("ICC Assembly of States Parties holds the final day of its 25th session",
     "World Forum, The Hague - session ran 30 Nov - 7 Dec - ICC"),
    ("UN Water Conference week: SEI hosts a Monday-evening online session",
     "Stockholm Environment Institute - Mon 7 Dec, 19:00 GST"),
    ("United States marks the 85th anniversary of Pearl Harbor",
     "National Pearl Harbor Remembrance Day - 7 Dec 1941 - 2026"),
    ("Monday's papers: a Sunday of war and votes, read on Monday morning",
     "Monday editions roundup - NZ Herald / wires"),
)
TIMELINE = (
    ("MON WELLINGTON", "Landslide campaign launches; golden-visa gap closed"),
    ("MON BEIJING", "Tusk visit begins; Wadephul strategic dialogue"),
    ("MON DUBAI", "GITEX Global 2026 opens"),
    ("10:00 GENEVA", "Speakers list opens, HRC Rohingya session"),
    ("MON THE HAGUE", "ICC Assembly final day"),
    ("19:00 GST ONLINE", "SEI Water Conference session"),
    ("MON UNITED STATES", "Pearl Harbor Remembrance Day, 85th"),
)
DATE_CHECK = (
    "Drone struck Riyadh's Al Faisaliah Tower - Sun 6 Dec",
    "Israel killed Hamas armed-wing chief Sbeih in Gaza - Sun 6 Dec",
    "Gambia's Barrow won a third term, 39.3% - results Sun 6 Dec",
    "Schumer announced his 2028 retirement - Sun 6 Dec",
    "Meta: 1.5M Australian teen accounts removed - Sun 6 Dec",
    "Nigeria Plateau attack toll rose to 80 - Sun 6 Dec",
    "China coast guard expelled a Japanese fishing boat - Sun 6 Dec",
    "Fujian tunnel fire killed 26 - broke out Fri 4 Dec",
)
TRUST = "OFFICIAL = primary/official source  ·  REPORTED = established newsroom reporting  ·  CLAIM = single-source claim"
FOOTER = "Sources: OHCHR - Chinese Foreign Ministry - Xinhua - China Daily - ICC - Earth Sciences NZ / NEMA - NZ Herald - SEI - GITEX - Early edition, compiled Mon 7 Dec 2026, 09:30 JST. Full-day refresh before the Wed 09:00 JST deadline."

# Coarse coastlines as (longitude, latitude) pairs.
LAND = (
    ((-167, 65), (-143, 70), (-122, 74), (-95, 75), (-77, 68), (-58, 53),
     (-66, 44), (-81, 30), (-82, 23), (-101, 18), (-111, 28), (-125, 49), (-148, 59)),
    ((-98, 21), (-87, 19), (-82, 10), (-76, 8), (-79, 15), (-91, 23)),
    ((-81, 10), (-68, 12), (-53, 5), (-35, -7), (-46, -24), (-60, -39),
     (-68, -55), (-74, -43), (-73, -22), (-80, -5)),
    ((-73, 60), (-51, 59), (-27, 74), (-20, 82), (-56, 84), (-71, 76)),
    ((-10, 37), (-10, 56), (5, 58), (18, 71), (42, 67), (62, 75), (95, 77),
     (123, 73), (165, 68), (179, 62), (150, 51), (143, 41), (122, 31),
     (109, 19), (104, 8), (94, 20), (81, 8), (68, 23), (54, 26),
     (47, 13), (34, 29), (28, 40), (15, 39), (3, 43)),
    ((-17, 15), (-10, 31), (10, 37), (32, 31), (43, 13), (51, 10),
     (42, -13), (33, -26), (19, -35), (11, -26), (7, -8), (-7, 4)),
    ((112, -22), (122, -16), (137, -12), (143, -11), (153, -27),
     (146, -39), (132, -34), (115, -35)),
    ((95, 3), (111, 1), (132, -4), (149, -5), (145, -10), (114, -8), (100, -5)),
    ((166, -45), (175, -36), (179, -37), (173, -46)),
)
PINS = (
    (46.2, 6.1, -13, 13), (39.9, 116.4, -12, -10), (39.9, 116.4, 14, 7),
    (25.2, 55.3, -13, -10), (-41.3, 174.8, -12, -11), (-41.3, 174.8, 14, 8),
    (52.1, 4.3, -12, -12), (24.5, 54.4, 13, 10), (21.3, -157.9, 0, 0),
    (-0.5, -150, 0, 0),
)
MAP_KEY = (
    ("1  Geneva", "2–3  Beijing", "4  Dubai", "5–6  Wellington"),
    ("7  The Hague", "8  Abu Dhabi", "9  Pearl Harbor", "10  Pacific"),
)


@lru_cache(maxsize=None)
def font(size, face="Sans"):
    return ImageFont.truetype(str(FONTS / f"DejaVu{face}.ttf"), size)


def wrap(draw, text, face, width):
    lines = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}" if line else word
        if line and draw.textlength(candidate, font=face) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + [line]


def block(draw, text, box, size, face="Sans", fill=INK):
    x, y, width, height = box
    for point in range(size, 7, -1):
        selected = font(point, face)
        lines = wrap(draw, text, selected, width - 2)
        step = point + 2
        bounds = [draw.textbbox((0, 0), line, font=selected, anchor="lt") for line in lines]
        if all(
            right - min(0, left) <= width and 0 <= index * step + top
            and index * step + bottom <= height
            for index, (left, top, right, bottom) in enumerate(bounds)
        ):
            for index, (line, (left, _, _, _)) in enumerate(zip(lines, bounds)):
                draw.text((x - min(0, left), y + index * step), line,
                          font=selected, fill=fill, anchor="lt")
            return
    raise ValueError(f"Text does not fit {box}: {text}")


def badge(draw, x, y, number, radius=9):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=RED)
    draw.text((x, y), str(number), font=font(11, "Sans-Bold"), fill=WHITE, anchor="mm")


def world_map(image, draw):
    x, y, width, height = 370, 502, 586, 113

    def project(latitude, longitude):
        return (x + (longitude + 180) / 360 * width,
                y + (90 - latitude) / 180 * height)

    mask = Image.new("1", image.size)
    land = ImageDraw.Draw(mask)
    for outline in LAND:
        land.polygon([project(lat, lon) for lon, lat in outline], fill=1)
    for dot_y in range(y, y + height, 4):
        for dot_x in range(x, x + width, 5):
            if mask.getpixel((dot_x, dot_y)):
                draw.ellipse((dot_x - 1, dot_y - 1, dot_x + 1, dot_y + 1), fill=RULE)
    labels = []
    for index, (latitude, longitude, dx, dy) in enumerate(PINS, 1):
        px, py = project(latitude, longitude)
        draw.line((px, py, px + dx, py + dy), fill=RED, width=1)
        draw.ellipse((px - 2, py - 2, px + 2, py + 2), fill=RED)
        labels.append((px + dx, py + dy, index))
    for px, py, index in labels:
        badge(draw, px, py, index, radius=8)


def render():
    image = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, SIZE - 1, 96), fill=NAVY)
    block(draw, "MONDAY 7 DECEMBER 2026", (28, 13, 968, 19), 16, "Sans-Bold", WHITE)
    block(draw, "ONE DAY IN 10 STORIES", (26, 33, 972, 57), 56, "Serif-Bold", WHITE)
    block(draw, DECK, (28, 105, 968, 34), 15, "Serif")
    block(draw, SCOPE, (28, 140, 968, 13), 11, "Sans-Bold", RED)

    for index, (number, label) in enumerate(NUMBERS):
        x = 28 + index * 162
        draw.rectangle((x, 160, x + 151, 205), outline=RULE)
        block(draw, number, (x + 7, 163, 137, 20), 22, "Serif-Bold", RED)
        block(draw, label, (x + 7, 183, 137, 20), 10)

    for index, (kicker, trust, headline, support, source) in enumerate(LEADS):
        x = 28 + (index % 2) * 490
        y = 213 + (index // 2) * 91
        draw.rectangle((x, y, x + 478, y + 85), fill=WHITE, outline=RULE)
        badge(draw, x + 14, y + 13, index + 1)
        block(draw, kicker, (x + 28, y + 7, 345, 12), 11, "Sans-Bold", RED)
        draw.rectangle((x + 399, y + 4, x + 470, y + 19), fill=NAVY)
        block(draw, trust, (x + 406, y + 7, 62, 10), 9, "Sans-Bold", WHITE)
        block(draw, headline, (x + 8, y + 22, 462, 35), 18, "Serif-Bold")
        block(draw, support, (x + 8, y + 57, 462, 18), 10)
        block(draw, source, (x + 8, y + 75, 462, 10), 9, "Sans-Bold")

    draw.rectangle((28, 490, 996, 622), outline=RULE)
    block(draw, "THE WORLD IN 10 STORIES", (40, 502, 306, 22), 19, "Serif-Bold")
    draw.line((40, 529, 340, 529), fill=RULE)
    for column, places in enumerate(MAP_KEY):
        for row, place in enumerate(places):
            block(draw, place, (40 + column * 150, 537 + row * 18, 144, 15), 12, "Sans-Bold", RED)
    world_map(image, draw)

    for index, (headline, source) in enumerate(BRIEFS):
        x = 28 + index * 245
        draw.rectangle((x, 630, x + 233, 714), fill=WHITE, outline=RULE)
        badge(draw, x + 15, 643, index + 7)
        block(draw, headline, (x + 30, 637, 196, 45), 14, "Serif-Bold")
        block(draw, source, (x + 8, 685, 218, 25), 10)

    draw.rectangle((28, 722, 996, 807), fill=NAVY)
    block(draw, "MONDAY TIMELINE", (38, 730, 940, 18), 15, "Serif-Bold", WHITE)
    draw.line((38, 750, 986, 750), fill=RULE)
    for index, (place, event) in enumerate(TIMELINE):
        x = 38 + index * 137
        if index:
            draw.line((x - 5, 755, x - 5, 798), fill=RULE)
        block(draw, place, (x, 757, 127, 13), 10, "Sans-Bold", WHITE)
        block(draw, event, (x, 772, 127, 32), 10, fill=WHITE)

    draw.rectangle((28, 815, 996, 945), fill=WHITE, outline=RED)
    block(draw, "DATE CHECK - NOT Monday 7 Dec, left out:", (40, 825, 944, 23), 18, "Serif-Bold", RED)
    draw.line((40, 850, 984, 850), fill=RULE)
    for index, item in enumerate(DATE_CHECK):
        x = 40 + (index // 4) * 479
        y = 858 + (index % 4) * 20
        draw.ellipse((x, y + 4, x + 4, y + 8), fill=RED)
        block(draw, item, (x + 11, y, 452, 17), 12)

    block(draw, TRUST, (28, 954, 968, 13), 10, "Sans-Bold")
    draw.line((28, 973, 996, 973), fill=RULE)
    block(draw, FOOTER, (28, 980, 968, 33), 11)
    return image


def main():
    image = render()
    with BytesIO() as jpeg:
        image.save(jpeg, format="JPEG", quality=88, optimize=True)
        size = jpeg.tell()
        if size > 1024 * 1024:
            raise ValueError(f"JPEG exceeds 1 MiB: {size} bytes")
        with Image.open(jpeg) as check:
            if check.size != (SIZE, SIZE):
                raise ValueError(f"Unexpected JPEG dimensions: {check.size}")
        OUTPUT.write_bytes(jpeg.getvalue())
    print(f"{OUTPUT.name}: {SIZE} × {SIZE}, {size:,} bytes")


if __name__ == "__main__":
    main()
