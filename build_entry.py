#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page as entry.png (1024x1024).

Deterministic: fixed layout, fixed fonts, no randomness, no timestamps, no
network. Run: python3 build_entry.py  ->  writes entry.png beside this file.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

# ---- palette (newsprint) ----
PAPER = (247, 243, 232)
INK = (17, 17, 17)
MUTED = (90, 84, 72)
RULE = (17, 17, 17)
RED = (139, 26, 26)
BLUE = (31, 68, 110)
LAND = (206, 198, 172)
LAND_LINE = (120, 110, 88)
SEA = (214, 228, 238)
CONFIRMED_BG = (31, 68, 110)
REPORTED_BG = (178, 58, 48)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading=None):
    """Draw wrapped text; returns y just below the last line."""
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


# ---- story data: (number, place, headline, body, status, source) ----
# Status is CONFIRMED or REPORTED exactly as the reporting stands.
LEADS = [
    (1, "KYIV", "Drone hits Kyiv mall roof: 5 dead, 31 hurt",
     "Russian drone hits a mall in Obolon; 6 killed in Kyiv and the region, "
     "53 hurt.", "CONFIRMED", "Kyiv military admin."),
    (2, "MAURITANIA", "Migrant boat feared sunk: 224 feared dead",
     "Boat from Senegal with 395 aboard feared sunk off Mauritania; "
     "171 survived.", "REPORTED", "Bargny mayor's office; IOM"),
    (3, "BEIJING", "Xi and Kim agree to expand cooperation",
     "Xi and Kim agree to deepen cooperation as Kim wraps up a state visit "
     "to Beijing.", "CONFIRMED", "State visit readout"),
]

STORIES = [
    (4, "HORMUZ", "Oil tanker hits sea mine, explodes in strait",
     "Tanker explodes on a mine; IRGC blames a wrong route.", "REPORTED",
     "Reuters"),
    (5, "ISRAEL", "Eisenkot back on track to unseat Netanyahu",
     "Allied lawmakers break with Netanyahu over coalition.", "REPORTED",
     "Knesset"),
    (6, "NEPAL", "3,915 missing in floods declared dead",
     "3,292 Nepalis and 623 foreigners declared dead.", "CONFIRMED",
     "Nepal govt"),
    (7, "CLIMATE", "November 2.05\u00b0C above pre-industrial",
     "Copernicus data points to a record-warm month.", "REPORTED",
     "Copernicus"),
    (8, "RIYADH", "Houthi missile debris hits office tower",
     "Debris strikes a tower in Riyadh; 4 injured.", "CONFIRMED",
     "Saudi coalition"),
    (9, "SAUDI", "Houthi strike kills Syria's navy chief",
     "Navy chief and 3 officers killed; both sides blame an error.",
     "REPORTED", "AP"),
    (10, "BERLIN", "Germany summons Russian ambassador",
     "Berlin protests its embassy damaged in the Kyiv strike.", "CONFIRMED",
     "Berlin"),
    (11, "WASHINGTON", "Nvidia chief testifies on China chips",
     "Jensen Huang testifies to the Senate Banking Committee.", "CONFIRMED",
     "US Senate"),
    (12, "BUFFETT", "Buffett donates $76bn+ in shares",
     "Buffett gives away $76bn+ in Berkshire stock.", "CONFIRMED",
     "Berkshire"),
    (13, "PAKISTAN", "Pakistani troops arrive in Saudi Arabia",
     "Islamabad cites its treaty duty to defend the kingdom.", "CONFIRMED",
     "Islamabad"),
    (14, "LONDON", "UK plans ban on ransom payments",
     "Hospitals and schools barred from paying ransoms.", "REPORTED",
     "UK govt"),
]

# ALSO items: headline kept short so each fits on one line in its column.
ALSO = [
    (15, "GAZA", "US force: 500 troops could deploy in 60 days", "REPORTED"),
    (16, "MOSCOW", "Russia summons UK, French envoys", "CONFIRMED"),
    (17, "BEIJING", "AVIC unveils light stealth fighter", "CONFIRMED"),
    (18, "SEOUL", "Ex-first lady Kim Keon Hee convicted", "CONFIRMED"),
    (19, "NEW YORK", "Man jailed 235 months in Pannun plot", "CONFIRMED"),
    (20, "MADRID", "Civil Guard asks judge to weigh Sanchez probe", "REPORTED"),
    (21, "DETROIT", "Ford recalls 704,152 vehicles over fumes", "CONFIRMED"),
    (22, "WASHINGTON", "US private payrolls add 76,000 jobs", "CONFIRMED"),
    (23, "MARKETS", "Bitcoin slips below $60,000", "CONFIRMED"),
    (24, "BUENOS AIRES", "Boca Juniors win Copa Argentina", "CONFIRMED"),
    (25, "CLIMATE", "El Nino near-certain through March 2027", "CONFIRMED"),
]

# KPI strip: (big number, label, sublabel)
KPIS = [
    ("224", "FEARED DEAD *", "Mauritania boat"),
    ("5", "KILLED", "Kyiv mall strike"),
    ("3,915", "DECLARED DEAD", "Nepal floods"),
    ("2.05\u00b0C", "NOVEMBER WARMTH", "above pre-industrial"),
    ("$76bn", "BUFFETT GIFT", "Berkshire shares"),
    ("76,000", "US JOBS ADDED", "private payrolls"),
]

# Region segments: (name, count, colour). Counts sum to 25.
REGIONS = [
    ("EUROPE", 5, (31, 68, 110)),
    ("MIDDLE EAST", 5, (139, 26, 26)),
    ("ASIA", 5, (42, 110, 72)),
    ("NORTH AMERICA", 5, (120, 82, 20)),
    ("GLOBAL", 3, (90, 84, 72)),
    ("AFRICA", 1, (150, 90, 40)),
    ("S. AMERICA", 1, (80, 90, 130)),
]

# Map pins: (story number, lon, lat) for place-based lead stories.
PINS = [
    (1, 30.5, 50.4), (2, -16.5, 19.5), (3, 116.4, 39.9), (4, 56.3, 26.6),
    (5, 34.8, 31.8), (6, 85.3, 27.7), (8, 46.7, 24.7), (10, 13.4, 52.5),
    (11, -77.0, 38.9), (12, -95.9, 41.3), (13, 73.1, 33.7), (14, -0.1, 51.5),
]

# Rough continent outlines (lon, lat), schematic equirectangular map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 35),
     (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20), (-110, 23),
     (-117, 33), (-125, 40), (-124, 48), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-40, 70), (-55, 76), (-68, 76), (-60, 70)],
    # South America
    [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-68, -52),
     (-73, -50), (-73, -37), (-70, -20), (-80, -5), (-81, 0)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70),
     (40, 68), (44, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (19, 42), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    # Africa
    [(-17, 15), (-16, 21), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (32, 31), (35, 28), (37, 22), (40, 15), (43, 11), (48, 11), (51, 10),
     (44, 2), (40, -5), (36, -18), (32, -26), (28, -33), (20, -35),
     (16, -28), (12, -18), (12, -6), (9, 4), (4, 6), (-8, 5), (-13, 8)],
    # Asia
    [(28, 45), (30, 46), (35, 45), (38, 42), (41, 41), (44, 39), (48, 38),
     (52, 37), (56, 38), (58, 39), (60, 40), (62, 42), (65, 43), (68, 44),
     (70, 46), (72, 48), (75, 50), (80, 52), (85, 55), (90, 58), (95, 60),
     (100, 62), (105, 65), (110, 68), (115, 70), (120, 72), (125, 72),
     (130, 71), (135, 71), (140, 72), (145, 71), (150, 70), (155, 69),
     (158, 66), (162, 60), (158, 52), (150, 59), (142, 55), (140, 50),
     (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (115, 23),
     (110, 20), (108, 12), (105, 9), (100, 8), (98, 10), (95, 16),
     (92, 21), (89, 22), (86, 20), (80, 15), (77, 8), (75, 12), (72, 20),
     (66, 25), (60, 25), (57, 26), (52, 27), (50, 29), (48, 30), (44, 29),
     (40, 28), (38, 24), (35, 29), (34, 31), (36, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (130, -13), (126, -14), (122, -17), (118, -20)],
]

MARGIN = 24
COL_W = (W - 2 * MARGIN - 16) // 2  # two-column width


def status_chip(draw, x, y, status):
    """Small status tag; returns its width."""
    fnt = font(SANS_B, 11)
    label = status
    w = int(text_w(draw, label, fnt)) + 12
    h = 16
    bg = CONFIRMED_BG if status == "CONFIRMED" else REPORTED_BG
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top bar ----
    d.rectangle([0, 0, W, 7], fill=INK)
    y = 13

    # ---- masthead ----
    mast = font(SERIF_B, 44)
    title = "THE WORLD IN ONE DAY"
    d.text(((W - text_w(d, title, mast)) / 2, y), title, font=mast, fill=INK)
    y += 52
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 7

    # ---- date, huge and prominent ----
    date_f = font(SERIF_B, 38)
    date = "THURSDAY 3 DECEMBER 2026"
    d.text(((W - text_w(d, date, date_f)) / 2, y), date, font=date_f, fill=RED)
    y += 46
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 9

    # ---- KPI strip: 6 boxes ----
    kpi_y = y
    gap = 8
    box_w = (W - 2 * MARGIN - 5 * gap) // 6
    box_h = 52
    for i, (num, lab, sub) in enumerate(KPIS):
        x0 = MARGIN + i * (box_w + gap)
        d.rectangle([x0, kpi_y, x0 + box_w, kpi_y + box_h], outline=RULE,
                    width=1, fill=(255, 255, 255))
        nf = font(SANS_B, 24)
        d.text((x0 + 8, kpi_y + 2), num, font=nf, fill=RED if i == 0 else INK)
        lf = font(SANS_B, 11)
        d.text((x0 + 8, kpi_y + 27), lab, font=lf, fill=INK)
        sf = font(SANS, 10)
        d.text((x0 + 8, kpi_y + 39), sub, font=sf, fill=MUTED)
    y = kpi_y + box_h + 8
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 6

    # ---- region bar (names + counts in the title line, counts in the bar) ----
    sec_f = font(SANS_B, 13)
    d.text((MARGIN, y),
           "WHERE THE NEWS CAME FROM  -  EUROPE 5  \u00b7  MIDDLE EAST 5  "
           "\u00b7  ASIA 5  \u00b7  N. AMERICA 5  \u00b7  GLOBAL 3  \u00b7  "
           "AFRICA 1  \u00b7  S. AMERICA 1",
           font=sec_f, fill=INK)
    y += 17
    bar_x0, bar_w, bar_h = MARGIN, W - 2 * MARGIN, 18
    total = sum(c for _, c, _ in REGIONS)
    assert total == 25, f"region counts sum to {total}, not 25"
    x = bar_x0
    for name, count, colour in REGIONS:
        seg_w = bar_w * count // total
        d.rectangle([x, y, x + seg_w, y + bar_h], fill=colour)
        if seg_w >= 24:
            cf = font(SANS_B, 12)
            lab = str(count)
            d.text((x + (seg_w - text_w(d, lab, cf)) / 2, y + 2), lab,
                   font=cf, fill=(255, 255, 255))
        x += seg_w
    y += bar_h + 6
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 6

    # ---- UTC timeline (axis only; no invented event times) ----
    d.text((MARGIN, y), "THE DAY IN UTC", font=sec_f, fill=INK)
    y += 17
    tl_x0, tl_w = MARGIN, W - 2 * MARGIN
    axis_y = y + 11
    d.line([(tl_x0, axis_y), (tl_x0 + tl_w, axis_y)], fill=INK, width=2)
    for i in range(5):
        tx = tl_x0 + i * tl_w // 4
        d.line([(tx, axis_y - 5), (tx, axis_y + 5)], fill=INK, width=2)
    seg_f = font(SANS_B, 12)
    for i, seg in enumerate(["MORNING", "AFTERNOON", "EVENING"]):
        cx = tl_x0 + (i * 2 + 1) * tl_w // 6
        d.text((cx - text_w(d, seg, seg_f) / 2, axis_y - 20), seg, font=seg_f,
               fill=BLUE)
    tick_f = font(SANS, 11)
    for i, hh in enumerate(["00:00 UTC", "06:00", "12:00", "18:00", "24:00 UTC"]):
        tx = tl_x0 + i * tl_w // 4
        lx = tx - text_w(d, hh, tick_f) / 2
        lx = max(tl_x0, min(lx, tl_x0 + tl_w - text_w(d, hh, tick_f)))
        d.text((lx, axis_y + 7), hh, font=tick_f, fill=MUTED)
    y = axis_y + 22
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 6

    # ---- schematic world map ----
    d.text((MARGIN, y), "WHERE IT HAPPENED", font=sec_f, fill=INK)
    mf = font(SANS, 11)
    note = "Numbered pins: the day's place-based lead stories"
    d.text((W - MARGIN - text_w(d, note, mf), y), note, font=mf, fill=MUTED)
    y += 17
    map_x0, map_y0 = MARGIN, y
    map_w, map_h = W - 2 * MARGIN, 51
    d.rectangle([map_x0, map_y0, map_x0 + map_w, map_y0 + map_h], fill=SEA,
                outline=RULE, width=1)

    def project(lon, lat):
        px = map_x0 + (lon + 180.0) / 360.0 * map_w
        py = map_y0 + (85.0 - lat) / 145.0 * map_h
        return px, py

    for poly in CONTINENTS:
        d.polygon([project(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_LINE)
    pin_f = font(SANS_B, 10)
    for num, lon, lat in PINS:
        px, py = project(lon, lat)
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        lab = str(num)
        d.text((px - text_w(d, lab, pin_f) / 2, py - 6), lab, font=pin_f,
               fill=(255, 255, 255))
    y = map_y0 + map_h + 7
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 7

    # ---- the three leads ----
    d.text((MARGIN, y), "THE LEADS", font=sec_f, fill=INK)
    y += 17
    lead_y = y
    lead_w = (W - 2 * MARGIN - 2 * 12) // 3
    lead_h = 108
    for i, (num, place, head, body, status, source) in enumerate(LEADS):
        x0 = MARGIN + i * (lead_w + 12)
        d.rectangle([x0, lead_y, x0 + lead_w, lead_y + lead_h], outline=RULE,
                    width=1, fill=(255, 255, 255))
        kick_f = font(SANS_B, 14)
        d.text((x0 + 10, lead_y + 5), f"{num}  {place}", font=kick_f, fill=RED)
        status_chip(d, x0 + lead_w - 102, lead_y + 5, status)
        hf = font(SANS_B, 16)
        hy = draw_wrapped(d, x0 + 10, lead_y + 24, head, hf, lead_w - 20, INK,
                          leading=18)
        bf = font(SANS, 13)
        by = draw_wrapped(d, x0 + 10, hy + 2, body, bf, lead_w - 20, INK,
                          leading=15)
        assert by <= lead_y + lead_h - 16, \
            f"lead {num} body overflows card (ends {by - lead_y} of {lead_h})"
        sf = font(SANS, 11)
        d.text((x0 + 10, lead_y + lead_h - 15), "Source: " + source, font=sf,
               fill=MUTED)
    y = lead_y + lead_h + 7
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 7

    # ---- stories 4-14, two columns ----
    d.text((MARGIN, y), "THE REST OF THE DAY", font=sec_f, fill=INK)
    y += 17
    col_top = y
    left = STORIES[:6]
    right = STORIES[6:]
    row_h = 46
    for col_i, group in enumerate((left, right)):
        x0 = MARGIN + col_i * (COL_W + 16)
        cy = col_top
        for num, place, head, body, status, source in group:
            kick_f = font(SANS_B, 13)
            d.text((x0, cy), f"{num}  {place}", font=kick_f, fill=RED)
            status_chip(d, x0 + COL_W - 100, cy, status)
            hf = font(SANS_B, 14)
            hy = draw_wrapped(d, x0, cy + 15, head, hf, COL_W, INK,
                              leading=16)
            bf = font(SANS, 12)
            full_body = body + " (" + source + ")"
            assert len(wrap(d, full_body, bf, COL_W)) == 1, \
                f"story {num} body wraps to 2 lines: {full_body}"
            by = draw_wrapped(d, x0, hy + 1, full_body, bf, COL_W, INK,
                              leading=14)
            assert by <= cy + row_h, \
                f"story {num} overflows its row (ends {by - cy} of {row_h})"
            cy += row_h
    y = col_top + 6 * row_h + 4
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 7

    # ---- also on Thursday: stories 15-25, one line each ----
    d.text((MARGIN, y), "ALSO ON THURSDAY", font=sec_f, fill=INK)
    y += 17
    also_top = y
    a_left = ALSO[:6]
    a_right = ALSO[6:]
    a_row_h = 19
    af = font(SANS, 12)
    af_b = font(SANS_B, 12)
    for col_i, group in enumerate((a_left, a_right)):
        x0 = MARGIN + col_i * (COL_W + 16)
        ay = also_top
        for num, place, head, status in group:
            prefix = f"{num} {place} - "
            status_txt = f" [{status}]"
            total_w = (text_w(d, prefix, af_b) + text_w(d, head, af)
                       + text_w(d, status_txt, af_b))
            assert total_w <= COL_W, \
                f"ALSO {num} too long ({total_w:.0f}px > {COL_W}px): {head}"
            d.text((x0, ay), prefix, font=af_b, fill=RED)
            px = x0 + text_w(d, prefix, af_b)
            d.text((px, ay), head, font=af, fill=INK)
            sx = px + text_w(d, head, af) + 4
            d.text((sx, ay), status_txt.strip(), font=af_b,
                   fill=CONFIRMED_BG if status == "CONFIRMED" else REPORTED_BG)
            ay += a_row_h
    y = also_top + 6 * a_row_h + 4
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 3

    # ---- footer: date check ----
    d.text((MARGIN, y), "DATE CHECK - NOT 3 DECEMBER, LEFT OUT ON PURPOSE",
           font=font(SANS_B, 12), fill=RED)
    y += 14
    ff = font(SANS, 12)
    foot = ("2 Dec: 24 killed across Ukraine in Wednesday's strikes; the Kharkiv "
            "bus-station strike that killed 6 was Wednesday too  -  30 Nov: the "
            "Duterte ICC hearing began  -  28 Nov: Taiwan local elections  -  "
            "27 Nov: Uganda Ebola mRNA vaccine trial.")
    y = draw_wrapped(d, MARGIN, y, foot, ff, W - 2 * MARGIN, INK, leading=15)
    y += 2
    d.text((MARGIN, y), "All 25 stories above happened, or were first reported, on Thursday "
           "3 December 2026. * 224 is the feared toll, not confirmed: only 4 deaths "
           "are officially confirmed.",
           font=font(SANS, 11), fill=MUTED)
    y += 13
    assert y <= H - 4, f"layout overflow: content ends at y={y}, page is {H}"
    return img


def main():
    img = render()
    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
