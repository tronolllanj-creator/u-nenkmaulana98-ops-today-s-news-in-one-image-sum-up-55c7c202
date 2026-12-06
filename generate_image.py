#!/usr/bin/env python3
import sys
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------
# GLOBAL CONSTANTS & PALETTE
# ---------------------------------------------------------
BG_COLOR = "#F7F1E3"
INK_COLOR = "#14213D"
ACCENT_RED = "#C1272D"
NAVY = "#1B2A4A"
TEAL = "#0E7C7B"
GOLD = "#D9A441"
WHITE = "#FFFFFF"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, int(size))
    except IOError:
        return ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        try:
            w = draw.textlength(test_line, font=font)
        except AttributeError:
            w = font.getlength(test_line)
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        y += leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    try:
        tw = draw.textlength(text, font=font)
    except AttributeError:
        tw = font.getlength(text)
    pad_x = 8
    pad_y = 4
    w = int(tw + pad_x * 2)
    h = int(12 + pad_y * 2)
    draw.rounded_rectangle([int(x), int(y), int(x + w), int(y + h)], radius=int(h/2), fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y - 1)), text, font=font, fill=WHITE)
    return w

# ---------------------------------------------------------
# GEOMETRIC SCENE HELPERS (ALL PRIMITIVES, COORDS INT)
# ---------------------------------------------------------
def sky_gradient(img, y0, y1, top, bottom):
    w, h = img.size
    draw = ImageDraw.Draw(img)
    r1, g1, b1 = top
    r2, g2, b2 = bottom
    y0_i = int(y0)
    y1_i = int(y1)
    span = max(1, y1_i - y0_i)
    for y in range(y0_i, y1_i):
        ratio = (y - y0_i) / span
        cr = int(r1 + (r2 - r1) * ratio)
        cg = int(g1 + (g2 - g1) * ratio)
        cb = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (w, y)], fill=(cr, cg, cb))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    x_i = int(x)
    y_top_i = int(y_top)
    y_bot_i = int(y_bot)
    w_i = int(w)
    steps = 6
    h_step = max(1, (y_bot_i - y_top_i) // steps)
    for i in range(steps):
        curr_y = y_bot_i - i * h_step
        rad = int(w_i * (0.3 + 0.1 * i))
        draw.ellipse([x_i - rad, curr_y - rad, x_i + rad, curr_y + rad], fill=fill)

def flames(draw, x0, y_base, w):
    x_i = int(x0)
    y_b_i = int(y_base)
    w_i = int(w)
    pts = [
        (x_i, y_b_i),
        (x_i + int(w_i * 0.2), y_b_i - int(w_i * 0.6)),
        (x_i + int(w_i * 0.4), y_b_i - int(w_i * 0.2)),
        (x_i + int(w_i * 0.5), y_b_i - int(w_i * 0.9)),
        (x_i + int(w_i * 0.6), y_b_i - int(w_i * 0.3)),
        (x_i + int(w_i * 0.8), y_b_i - int(w_i * 0.7)),
        (x_i + w_i, y_b_i)
    ]
    draw.polygon(pts, fill=ACCENT_RED)

def building_row(draw, x0, base_y, widths, heights, fill, win):
    curr_x = int(x0)
    b_y = int(base_y)
    for w, h in zip(widths, heights):
        w_i = int(w)
        h_i = int(h)
        draw.rectangle([curr_x, b_y - h_i, curr_x + w_i, b_y], fill=fill)
        if win:
            wx = curr_x + 4
            wy = b_y - h_i + 4
            while wy < b_y - 6:
                wx_iter = wx
                while wx_iter < curr_x + w_i - 4:
                    draw.rectangle([wx_iter, wy, wx_iter + 3, wy + 5], fill=win)
                    wx_iter += 8
                wy += 10
        curr_x += w_i + 2

def chart_down(draw, x, y_base, w, n, fill):
    x_i = int(x)
    y_i = int(y_base)
    w_i = int(w)
    step = max(2, w_i // max(1, n - 1))
    pts = []
    for i in range(n):
        px = x_i + i * step
        py = y_i - int(10 + (i * 4) % 25 + (i * i * 1.5) % 30)
        pts.append((px, py))
    if len(pts) > 1:
        draw.line(pts, fill=fill, width=3)
    for pt in pts:
        draw.ellipse([pt[0]-3, pt[1]-3, pt[0]+3, pt[1]+3], fill=fill)

def satellite(draw, cx, cy, s):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    draw.ellipse([cx_i - s_i//2, cy_i - s_i//2, cx_i + s_i//2, cy_i + s_i//2], fill=NAVY, outline=GOLD, width=2)
    draw.rectangle([cx_i - s_i, cy_i - 3, cx_i - s_i//2, cy_i + 3], fill=TEAL)
    draw.rectangle([cx_i + s_i//2, cy_i - 3, cx_i + s_i, cy_i + 3], fill=TEAL)
    draw.line([cx_i - s_i, cy_i - s_i, cx_i + s_i, cy_i + s_i], fill=ACCENT_RED, width=1)

def jet(draw, cx, cy, s, fill):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    pts = [
        (cx_i + s_i, cy_i),
        (cx_i - s_i, cy_i - int(s_i * 0.4)),
        (cx_i - int(s_i * 0.5), cy_i),
        (cx_i - s_i, cy_i + int(s_i * 0.4))
    ]
    draw.polygon(pts, fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    x0_i, y0_i, x1_i, y1_i = int(x0), int(y0), int(x1), int(y1)
    hull_pts = [
        (x0_i, y1_i - 10),
        (x1_i, y1_i - 10),
        (x1_i - 15, y1_i),
        (x0_i + 15, y1_i)
    ]
    draw.polygon(hull_pts, fill=fill)
    draw.rectangle([x0_i + 20, y0_i, x1_i - 20, y1_i - 10], fill=TEAL)

def capitol_dome(draw, cx, base_y, s, fill):
    cx_i, cy_i, s_i = int(cx), int(base_y), int(s)
    draw.rectangle([cx_i - s_i//2, cy_i - int(s_i*0.6), cx_i + s_i//2, cy_i], fill=fill)
    dome_box = [cx_i - int(s_i*0.4), cy_i - int(s_i*1.2), cx_i + int(s_i*0.4), cy_i - int(s_i*0.6)]
    draw.pieslice(dome_box, 180, 360, fill=fill)
    draw.line([cx_i, cy_i - int(s_i*1.4), cx_i, cy_i - int(s_i*1.2)], fill=fill, width=2)

def book_phone(draw, cx, cy, s, fill):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    draw.rectangle([cx_i - s_i, cy_i - int(s_i*0.7), cx_i + s_i, cy_i + int(s_i*0.7)], fill=fill)
    draw.line([cx_i, cy_i - int(s_i*0.7), cx_i, cy_i + int(s_i*0.7)], fill=BG_COLOR, width=2)

def chess_board(draw, x, y, s):
    x_i, y_i, s_i = int(x), int(y), int(s)
    cell = s_i // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x_i + c*cell, y_i + r*cell, x_i + (c+1)*cell, y_i + (r+1)*cell], fill=NAVY)
            else:
                draw.rectangle([x_i + c*cell, y_i + r*cell, x_i + (c+1)*cell, y_i + (r+1)*cell], fill=WHITE)

def quake_crack(draw, x, y, w, h):
    x_i, y_i, w_i, h_i = int(x), int(y), int(w), int(h)
    pts = [
        (x_i + w_i // 2, y_i),
        (x_i + w_i // 2 + 5, y_i + h_i // 4),
        (x_i + w_i // 2 - 5, y_i + h_i // 2),
        (x_i + w_i // 2 + 8, y_i + int(h_i * 0.75)),
        (x_i + w_i // 2, y_i + h_i)
    ]
    draw.line(pts, fill=ACCENT_RED, width=3)

def coin_circle(draw, cx, cy, r, fill, label):
    cx_i, cy_i, r_i = int(cx), int(cy), int(r)
    draw.ellipse([cx_i - r_i, cy_i - r_i, cx_i + r_i, cy_i + r_i], fill=fill, outline=GOLD, width=3)
    font = get_font(14, bold=True)
    draw.text((cx_i - 6, cy_i - 8), label, font=font, fill=WHITE)

def crown(draw, cx, cy, s, fill):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    pts = [
        (cx_i - s_i, cy_i + s_i//2),
        (cx_i + s_i, cy_i + s_i//2),
        (cx_i + s_i, cy_i - s_i//2),
        (cx_i + s_i//2, cy_i),
        (cx_i, cy_i - s_i),
        (cx_i - s_i//2, cy_i),
        (cx_i - s_i, cy_i - s_i//2)
    ]
    draw.polygon(pts, fill=fill)

# ---------------------------------------------------------
# DRAW VARIANT 1 (DENSE COVER LAYOUT)
# ---------------------------------------------------------
def draw_variant1(img):
    draw = ImageDraw.Draw(img)

    # 1. Masthead y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill=NAVY)
    font_date = get_font(28, bold=True)
    font_sub = get_font(14, bold=False)
    draw.text((int(1024/2 - 180), 8), "MONDAY 7 DECEMBER 2026", font=font_date, fill=GOLD)
    draw.text((int(1024/2 - 80), 40), "40 STORIES  |  29 REGIONS", font=font_sub, fill=WHITE)

    # 2. Hero y 64-280, Story 4 (Lead)
    sky_gradient(img, 64, 232, (30, 40, 60), (100, 110, 130))
    building_row(draw, 50, 200, [40, 50, 35, 60, 45], [100, 130, 90, 140, 110], (20, 30, 50), GOLD)
    building_row(draw, 600, 200, [50, 40, 55, 45], [120, 90, 135, 110], (20, 30, 50), GOLD)
    smoke_plume(draw, 200, 120, 180, 40, (200, 200, 200))
    flames(draw, 180, 200, 50)
    smoke_plume(draw, 700, 100, 170, 50, (180, 180, 180))
    flames(draw, 680, 200, 60)

    draw.rectangle([0, 232, 1024, 280], fill=NAVY)
    hero_headline = "Russian strikes hit Kyiv, Kaniv dam and Zaporizhzhia; 12 killed"
    font_hh = get_font(20, bold=True)
    draw.text((20, 236), hero_headline, font=font_hh, fill=WHITE)
    hero_sub = "Missile and drone attacks kill at least 12; the UK ambassador's residence was damaged."
    font_hs = get_font(13, bold=False)
    draw.text((20, 260), hero_sub, font=font_hs, fill=GOLD)

    # 3. Twelve Scene Cards y 280-848 (4 cols x 3 rows)
    # Stories 2 to 13
    cards_data = [
        ("Militants attack Reko Diq mine; 8 hostages killed", "Pakistan", "building_smoke", "Gunmen seized the Barrick copper-gold camp in Balochistan."),
        ("US military executes Fort Hood shooter by firing squad", "United States", "jet", "Nidal Hasan executed at Fort Hood, Texas, the first US military execution in over 60 years."),
        ("Israel kills Hamas military chief in Gaza strike", "Gaza", "flames", "The Israeli military says the chief of Hamas armed wing was killed."),
        ("China tests satellite-based missile interception", "China", "satellite", "China used an orbiting satellite to try to intercept a missile."),
        ("US F-16 crashes near Strait of Hormuz; pilot rescued", "Iran", "jet", "The jet went down near Hormuz; a drone boat picked up the pilot."),
        ("Truck fire in China expressway tunnel kills 26", "China", "flames", "A truck caught fire in a Fujian highway tunnel, trapping 26 people."),
        ("Trump names Mike Waltz White House press secretary", "United States", "capitol", "The UN ambassador takes the job from 1 January 2027."),
        ("Ex-Trump adviser John Bolton jailed", "United States", "book", "Sentenced to six months in prison."),
        ("Iran holds firm on conditions to reopen Hormuz", "Iran", "tanker", "Tehran says no exceptions and no discounts."),
        ("Saudi coalition strikes Houthis as Riyadh threatened", "Yemen", "jet", "The Saudi-led coalition responds after Houthis threaten Riyadh."),
        ("US jobs fell by 6,000 in November", "United States", "chart", "A surprise payrolls drop lifts safe havens."),
        ("Gold climbs toward $3,800 after jobs shock", "Markets", "coin", "Gold rises as the payrolls surprise lifts safe-haven demand.")
    ]

    cols = 4
    card_w = 250
    card_h = 189
    gap_x = 8
    gap_y = 6
    start_x = 8
    start_y = 280

    for idx, (headline, region, stype, summary) in enumerate(cards_data):
        c = idx % cols
        r = idx // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)

        # Draw card background
        draw.rectangle([x, y, x + card_w, y + card_h], fill=BG_COLOR, outline=NAVY, width=1)
        
        # Draw mini scene top (height 95)
        scene_y0 = y
        scene_y1 = y + 95
        if stype == "building_smoke":
            sky_gradient(img, scene_y0, scene_y1, (210, 170, 170), (140, 110, 110))
            building_row(draw, x + 15, scene_y1, [35, 45, 40], [45, 65, 55], (40, 50, 70), None)
            smoke_plume(draw, x + 100, scene_y0 + 15, scene_y1, 20, (240, 240, 240))
        elif stype == "jet":
            sky_gradient(img, scene_y0, scene_y1, (180, 210, 240), (110, 150, 190))
            jet(draw, x + card_w//2, scene_y0 + 45, 30, WHITE)
        elif stype == "flames":
            sky_gradient(img, scene_y0, scene_y1, (230, 150, 150), (150, 100, 100))
            flames(draw, x + card_w//2 - 25, scene_y1, 50)
        elif stype == "satellite":
            sky_gradient(img, scene_y0, scene_y1, (130, 160, 210), (170, 190, 220))
            satellite(draw, x + card_w//2, scene_y0 + 45, 25)
        elif stype == "capitol":
            sky_gradient(img, scene_y0, scene_y1, (180, 205, 230), (120, 150, 180))
            capitol_dome(draw, x + card_w//2, scene_y1 - 10, 35, WHITE)
        elif stype == "book":
            sky_gradient(img, scene_y0, scene_y1, (200, 200, 200), (130, 130, 130))
            book_phone(draw, x + card_w//2, scene_y0 + 45, 25, GOLD)
        elif stype == "tanker":
            sky_gradient(img, scene_y0, scene_y1, (160, 210, 230), (100, 150, 180))
            tanker_ship(draw, x + 10, scene_y0 + 25, x + card_w - 10, scene_y1 - 2, NAVY)
        elif stype == "chart":
            sky_gradient(img, scene_y0, scene_y1, (170, 220, 170), (110, 160, 110))
            chart_down(draw, x + 15, scene_y1 - 15, card_w - 30, 6, ACCENT_RED)
        elif stype == "coin":
            sky_gradient(img, scene_y0, scene_y1, (230, 210, 160), (170, 150, 100))
            coin_circle(draw, x + card_w//2, scene_y0 + 45, 22, GOLD, "$")
        else:
            sky_gradient(img, scene_y0, scene_y1, (200, 200, 200), (130, 130, 130))

        # Text band below scene
        text_y = scene_y1 + 4
        draw_chip(draw, x + 6, text_y, region, NAVY)
        
        font_h = get_font(13, bold=True)
        wrapped = wrap_text(draw, headline, font_h, card_w - 16)
        draw_wrapped(draw, (x + 8, text_y + 26), wrapped[:2], font_h, INK_COLOR, 15)

        font_sum = get_font(11, bold=False)
        sum_wrapped = wrap_text(draw, summary, font_sum, card_w - 16)
        if sum_wrapped:
            test_str = sum_wrapped[0]
            try:
                while draw.textlength(test_str, font=font_sum) > (card_w - 16) and len(test_str) > 3:
                    test_str = test_str[:-4] + "..."
            except AttributeError:
                pass
            draw.text((x + 8, text_y + 56), test_str, font=font_sum, fill=INK_COLOR)

    # 4. Briefs strip y 848-1024 NAVY
    draw.rectangle([0, 848, 1024, 1024], fill=NAVY)
    font_bhead = get_font(13, bold=True)
    draw.text((12, 854), "MORE FROM 7 DECEMBER — GLOBAL BRIEFS", font=font_bhead, fill=GOLD)

    # Remaining stories (14 to 40) in 3 columns x 9 rows
    remaining_stories = [
        "Pope condemns attacks on Palestinian churches",
        "Bitcoin falls below $43,000 on encryption fears",
        "Gambians vote in presidential election",
        "Georgia beats Texas 34-17 for third straight SEC title",
        "Italy wins fourth straight Davis Cup in Bologna",
        "MLB locks out its players over salary cap",
        "Schumer to retire in 2028: 'It's time to pass the torch'",
        "Australia remembers Bondi shooting victims, almost one year on",
        "Sri Lanka arrests 120 in Chinese-backed scam crackdown",
        "US launches audit of H-1B visa, PERM programmes",
        "Nepal returns remains of 10 flood victims to families",
        "Market building collapses in Indonesia's East Java, 2 dead",
        "Surfer killed in suspected shark attack in south Australia",
        "Search for missing MH370 plane resumes, families say",
        "Meta says Australia social media ban hit 1.5M accounts",
        "Migrant boat sinks off Tunisia; 23 dead",
        "Nigeria Plateau attacks kill more than 30",
        "Papua New Guinea protests turn deadly with mass displacement",
        "Australia faces bushfire risk in heatwave",
        "Pretorius youngest to centuries in all three formats",
        "Suryakumar Yadav reaches 10,000 T20 runs",
        "Kim Jong Un visits China and meets Xi, securing support",
        "Israel's president tasks Eisenkot with forming government",
        "Hong Kong court convicts in Abby Choi murder",
        "Greece tax site taken offline by cyber-attack",
        "Cuba condemns leaflet plane over Havana",
        "Haiti forces retake gang stronghold district from Ti Lapli"
    ]

    col_xs = [12, 354, 696]
    max_w = 316
    start_ry = 878
    row_h = 13
    font_brief = get_font(11, bold=False)

    for i, s_text in enumerate(remaining_stories):
        col_idx = i // 9
        row_idx = i % 9
        if col_idx >= 3:
            break
        bx = col_xs[col_idx]
        by = start_ry + row_idx * row_h

        # Truncate text if needed
        test_str = s_text
        try:
            while draw.textlength(test_str, font=font_brief) > max_w and len(test_str) > 3:
                test_str = test_str[:-4] + "..."
        except AttributeError:
            pass

        draw.text((bx, by), test_str, font=font_brief, fill=WHITE)

    # Footer
    font_footer = get_font(11, bold=True)
    draw.text((int(1024/2 - 170), 1008), "All stories first reported 6-7 December 2026", font=font_footer, fill=GOLD)

# ---------------------------------------------------------
# MAIN DISPATCHER
# ---------------------------------------------------------
def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    img = Image.new("RGB", (1024, 1024), color=BG_COLOR)
    
    draw_fn = globals().get("draw_variant" + variant)
    if draw_fn:
        draw_fn(img)
    else:
        draw_variant1(img)
        
    filename = f"variant_{variant}.png"
    img.save(filename, "PNG")
    print(f"wrote {filename} 1024x1024 bytes {img.width * img.height}")

#!/usr/bin/env python3
import sys
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------
# GLOBAL CONSTANTS & PALETTE
# ---------------------------------------------------------
BG_COLOR = "#F7F1E3"
INK_COLOR = "#14213D"
ACCENT_RED = "#C1272D"
NAVY = "#1B2A4A"
TEAL = "#0E7C7B"
GOLD = "#D9A441"
WHITE = "#FFFFFF"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, int(size))
    except IOError:
        return ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        try:
            w = draw.textlength(test_line, font=font)
        except AttributeError:
            w = font.getlength(test_line)
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        y += leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    try:
        tw = draw.textlength(text, font=font)
    except AttributeError:
        tw = font.getlength(text)
    pad_x = 8
    pad_y = 4
    w = int(tw + pad_x * 2)
    h = int(12 + pad_y * 2)
    draw.rounded_rectangle([int(x), int(y), int(x + w), int(y + h)], radius=int(h/2), fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y - 1)), text, font=font, fill=WHITE)
    return w

# ---------------------------------------------------------
# GEOMETRIC SCENE HELPERS (ALL PRIMITIVES, COORDS INT)
# ---------------------------------------------------------
def sky_gradient(img, y0, y1, top, bottom):
    w, h = img.size
    draw = ImageDraw.Draw(img)
    r1, g1, b1 = top
    r2, g2, b2 = bottom
    y0_i = int(y0)
    y1_i = int(y1)
    span = max(1, y1_i - y0_i)
    for y in range(y0_i, y1_i):
        ratio = (y - y0_i) / span
        cr = int(r1 + (r2 - r1) * ratio)
        cg = int(g1 + (g2 - g1) * ratio)
        cb = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (w, y)], fill=(cr, cg, cb))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    x_i = int(x)
    y_top_i = int(y_top)
    y_bot_i = int(y_bot)
    w_i = int(w)
    steps = 6
    h_step = max(1, (y_bot_i - y_top_i) // steps)
    for i in range(steps):
        curr_y = y_bot_i - i * h_step
        rad = int(w_i * (0.3 + 0.1 * i))
        draw.ellipse([x_i - rad, curr_y - rad, x_i + rad, curr_y + rad], fill=fill)

def flames(draw, x0, y_base, w):
    x_i = int(x0)
    y_b_i = int(y_base)
    w_i = int(w)
    pts = [
        (x_i, y_b_i),
        (x_i + int(w_i * 0.2), y_b_i - int(w_i * 0.6)),
        (x_i + int(w_i * 0.4), y_b_i - int(w_i * 0.2)),
        (x_i + int(w_i * 0.5), y_b_i - int(w_i * 0.9)),
        (x_i + int(w_i * 0.6), y_b_i - int(w_i * 0.3)),
        (x_i + int(w_i * 0.8), y_b_i - int(w_i * 0.7)),
        (x_i + w_i, y_b_i)
    ]
    draw.polygon(pts, fill=ACCENT_RED)

def building_row(draw, x0, base_y, widths, heights, fill, win):
    curr_x = int(x0)
    b_y = int(base_y)
    for w, h in zip(widths, heights):
        w_i = int(w)
        h_i = int(h)
        draw.rectangle([curr_x, b_y - h_i, curr_x + w_i, b_y], fill=fill)
        if win:
            wx = curr_x + 4
            wy = b_y - h_i + 4
            while wy < b_y - 6:
                wx_iter = wx
                while wx_iter < curr_x + w_i - 4:
                    draw.rectangle([wx_iter, wy, wx_iter + 3, wy + 5], fill=win)
                    wx_iter += 8
                wy += 10
        curr_x += w_i + 2

def chart_down(draw, x, y_base, w, n, fill):
    x_i = int(x)
    y_i = int(y_base)
    w_i = int(w)
    step = max(2, w_i // max(1, n - 1))
    pts = []
    for i in range(n):
        px = x_i + i * step
        py = y_i - int(10 + (i * 4) % 25 + (i * i * 1.5) % 30)
        pts.append((px, py))
    if len(pts) > 1:
        draw.line(pts, fill=fill, width=3)
    for pt in pts:
        draw.ellipse([pt[0]-3, pt[1]-3, pt[0]+3, pt[1]+3], fill=fill)

def satellite(draw, cx, cy, s):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    draw.ellipse([cx_i - s_i//2, cy_i - s_i//2, cx_i + s_i//2, cy_i + s_i//2], fill=NAVY, outline=GOLD, width=2)
    draw.rectangle([cx_i - s_i, cy_i - 3, cx_i - s_i//2, cy_i + 3], fill=TEAL)
    draw.rectangle([cx_i + s_i//2, cy_i - 3, cx_i + s_i, cy_i + 3], fill=TEAL)
    draw.line([cx_i - s_i, cy_i - s_i, cx_i + s_i, cy_i + s_i], fill=ACCENT_RED, width=1)

def jet(draw, cx, cy, s, fill):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    pts = [
        (cx_i + s_i, cy_i),
        (cx_i - s_i, cy_i - int(s_i * 0.4)),
        (cx_i - int(s_i * 0.5), cy_i),
        (cx_i - s_i, cy_i + int(s_i * 0.4))
    ]
    draw.polygon(pts, fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    x0_i, y0_i, x1_i, y1_i = int(x0), int(y0), int(x1), int(y1)
    hull_pts = [
        (x0_i, y1_i - 10),
        (x1_i, y1_i - 10),
        (x1_i - 15, y1_i),
        (x0_i + 15, y1_i)
    ]
    draw.polygon(hull_pts, fill=fill)
    draw.rectangle([x0_i + 20, y0_i, x1_i - 20, y1_i - 10], fill=TEAL)

def capitol_dome(draw, cx, base_y, s, fill):
    cx_i, cy_i, s_i = int(cx), int(base_y), int(s)
    draw.rectangle([cx_i - s_i//2, cy_i - int(s_i*0.6), cx_i + s_i//2, cy_i], fill=fill)
    dome_box = [cx_i - int(s_i*0.4), cy_i - int(s_i*1.2), cx_i + int(s_i*0.4), cy_i - int(s_i*0.6)]
    draw.pieslice(dome_box, 180, 360, fill=fill)
    draw.line([cx_i, cy_i - int(s_i*1.4), cx_i, cy_i - int(s_i*1.2)], fill=fill, width=2)

def book_phone(draw, cx, cy, s, fill):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    draw.rectangle([cx_i - s_i, cy_i - int(s_i*0.7), cx_i + s_i, cy_i + int(s_i*0.7)], fill=fill)
    draw.line([cx_i, cy_i - int(s_i*0.7), cx_i, cy_i + int(s_i*0.7)], fill=BG_COLOR, width=2)

def chess_board(draw, x, y, s):
    x_i, y_i, s_i = int(x), int(y), int(s)
    cell = s_i // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x_i + c*cell, y_i + r*cell, x_i + (c+1)*cell, y_i + (r+1)*cell], fill=NAVY)
            else:
                draw.rectangle([x_i + c*cell, y_i + r*cell, x_i + (c+1)*cell, y_i + (r+1)*cell], fill=WHITE)

def quake_crack(draw, x, y, w, h):
    x_i, y_i, w_i, h_i = int(x), int(y), int(w), int(h)
    pts = [
        (x_i + w_i // 2, y_i),
        (x_i + w_i // 2 + 5, y_i + h_i // 4),
        (x_i + w_i // 2 - 5, y_i + h_i // 2),
        (x_i + w_i // 2 + 8, y_i + int(h_i * 0.75)),
        (x_i + w_i // 2, y_i + h_i)
    ]
    draw.line(pts, fill=ACCENT_RED, width=3)

def coin_circle(draw, cx, cy, r, fill, label):
    cx_i, cy_i, r_i = int(cx), int(cy), int(r)
    draw.ellipse([cx_i - r_i, cy_i - r_i, cx_i + r_i, cy_i + r_i], fill=fill, outline=GOLD, width=3)
    font = get_font(14, bold=True)
    draw.text((cx_i - 6, cy_i - 8), label, font=font, fill=WHITE)

def crown(draw, cx, cy, s, fill):
    cx_i, cy_i, s_i = int(cx), int(cy), int(s)
    pts = [
        (cx_i - s_i, cy_i + s_i//2),
        (cx_i + s_i, cy_i + s_i//2),
        (cx_i + s_i, cy_i - s_i//2),
        (cx_i + s_i//2, cy_i),
        (cx_i, cy_i - s_i),
        (cx_i - s_i//2, cy_i),
        (cx_i - s_i, cy_i - s_i//2)
    ]
    draw.polygon(pts, fill=fill)

# ---------------------------------------------------------
# DRAW VARIANT 1 (DENSE COVER LAYOUT)
# ---------------------------------------------------------
def draw_variant1(img):
    draw = ImageDraw.Draw(img)

    # 1. Masthead y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill=NAVY)
    font_date = get_font(28, bold=True)
    font_sub = get_font(14, bold=False)
    draw.text((int(1024/2 - 180), 8), "MONDAY 7 DECEMBER 2026", font=font_date, fill=GOLD)
    draw.text((int(1024/2 - 80), 40), "40 STORIES  |  29 REGIONS", font=font_sub, fill=WHITE)

    # 2. Hero y 64-280, Story 4 (Lead)
    sky_gradient(img, 64, 232, (30, 40, 60), (100, 110, 130))
    building_row(draw, 50, 200, [40, 50, 35, 60, 45], [100, 130, 90, 140, 110], (20, 30, 50), GOLD)
    building_row(draw, 600, 200, [50, 40, 55, 45], [120, 90, 135, 110], (20, 30, 50), GOLD)
    smoke_plume(draw, 200, 120, 180, 40, (200, 200, 200))
    flames(draw, 180, 200, 50)
    smoke_plume(draw, 700, 100, 170, 50, (180, 180, 180))
    flames(draw, 680, 200, 60)

    draw.rectangle([0, 232, 1024, 280], fill=NAVY)
    hero_headline = "Russian strikes hit Kyiv, Kaniv dam and Zaporizhzhia; 12 killed"
    font_hh = get_font(20, bold=True)
    draw.text((20, 236), hero_headline, font=font_hh, fill=WHITE)
    hero_sub = "Missile and drone attacks kill at least 12; the UK ambassador's residence was damaged."
    font_hs = get_font(13, bold=False)
    draw.text((20, 260), hero_sub, font=font_hs, fill=GOLD)

    # 3. Twelve Scene Cards y 280-848 (4 cols x 3 rows)
    # Stories 2 to 13
    cards_data = [
        ("Militants attack Reko Diq mine; 8 hostages killed", "Pakistan", "building_smoke", "Gunmen seized the Barrick copper-gold camp in Balochistan."),
        ("US military executes Fort Hood shooter by firing squad", "United States", "jet", "Nidal Hasan executed at Fort Hood, Texas, the first US military execution in over 60 years."),
        ("Israel kills Hamas military chief in Gaza strike", "Gaza", "flames", "The Israeli military says the chief of Hamas armed wing was killed."),
        ("China tests satellite-based missile interception", "China", "satellite", "China used an orbiting satellite to try to intercept a missile."),
        ("US F-16 crashes near Strait of Hormuz; pilot rescued", "Iran", "jet", "The jet went down near Hormuz; a drone boat picked up the pilot."),
        ("Truck fire in China expressway tunnel kills 26", "China", "flames", "A truck caught fire in a Fujian highway tunnel, trapping 26 people."),
        ("Trump names Mike Waltz White House press secretary", "United States", "capitol", "The UN ambassador takes the job from 1 January 2027."),
        ("Ex-Trump adviser John Bolton jailed", "United States", "book", "Sentenced to six months in prison."),
        ("Iran holds firm on conditions to reopen Hormuz", "Iran", "tanker", "Tehran says no exceptions and no discounts."),
        ("Saudi coalition strikes Houthis as Riyadh threatened", "Yemen", "jet", "The Saudi-led coalition responds after Houthis threaten Riyadh."),
        ("US jobs fell by 6,000 in November", "United States", "chart", "A surprise payrolls drop lifts safe havens."),
        ("Gold climbs toward $3,800 after jobs shock", "Markets", "coin", "Gold rises as the payrolls surprise lifts safe-haven demand.")
    ]

    cols = 4
    card_w = 250
    card_h = 189
    gap_x = 8
    gap_y = 6
    start_x = 8
    start_y = 280

    for idx, (headline, region, stype, summary) in enumerate(cards_data):
        c = idx % cols
        r = idx // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)

        # Draw card background
        draw.rectangle([x, y, x + card_w, y + card_h], fill=BG_COLOR, outline=NAVY, width=1)
        
        # Draw mini scene top (height 95)
        scene_y0 = y
        scene_y1 = y + 95
        if stype == "building_smoke":
            sky_gradient(img, scene_y0, scene_y1, (210, 170, 170), (140, 110, 110))
            building_row(draw, x + 15, scene_y1, [35, 45, 40], [45, 65, 55], (40, 50, 70), None)
            smoke_plume(draw, x + 100, scene_y0 + 15, scene_y1, 20, (240, 240, 240))
        elif stype == "jet":
            sky_gradient(img, scene_y0, scene_y1, (180, 210, 240), (110, 150, 190))
            jet(draw, x + card_w//2, scene_y0 + 45, 30, WHITE)
        elif stype == "flames":
            sky_gradient(img, scene_y0, scene_y1, (230, 150, 150), (150, 100, 100))
            flames(draw, x + card_w//2 - 25, scene_y1, 50)
        elif stype == "satellite":
            sky_gradient(img, scene_y0, scene_y1, (130, 160, 210), (170, 190, 220))
            satellite(draw, x + card_w//2, scene_y0 + 45, 25)
        elif stype == "capitol":
            sky_gradient(img, scene_y0, scene_y1, (180, 205, 230), (120, 150, 180))
            capitol_dome(draw, x + card_w//2, scene_y1 - 10, 35, WHITE)
        elif stype == "book":
            sky_gradient(img, scene_y0, scene_y1, (200, 200, 200), (130, 130, 130))
            book_phone(draw, x + card_w//2, scene_y0 + 45, 25, GOLD)
        elif stype == "tanker":
            sky_gradient(img, scene_y0, scene_y1, (160, 210, 230), (100, 150, 180))
            tanker_ship(draw, x + 10, scene_y0 + 25, x + card_w - 10, scene_y1 - 2, NAVY)
        elif stype == "chart":
            sky_gradient(img, scene_y0, scene_y1, (170, 220, 170), (110, 160, 110))
            chart_down(draw, x + 15, scene_y1 - 15, card_w - 30, 6, ACCENT_RED)
        elif stype == "coin":
            sky_gradient(img, scene_y0, scene_y1, (230, 210, 160), (170, 150, 100))
            coin_circle(draw, x + card_w//2, scene_y0 + 45, 22, GOLD, "$")
        else:
            sky_gradient(img, scene_y0, scene_y1, (200, 200, 200), (130, 130, 130))

        # Text band below scene
        text_y = scene_y1 + 4
        draw_chip(draw, x + 6, text_y, region, NAVY)
        
        font_h = get_font(13, bold=True)
        wrapped = wrap_text(draw, headline, font_h, card_w - 16)
        draw_wrapped(draw, (x + 8, text_y + 26), wrapped[:2], font_h, INK_COLOR, 15)

        font_sum = get_font(11, bold=False)
        sum_wrapped = wrap_text(draw, summary, font_sum, card_w - 16)
        if sum_wrapped:
            test_str = sum_wrapped[0]
            try:
                while draw.textlength(test_str, font=font_sum) > (card_w - 16) and len(test_str) > 3:
                    test_str = test_str[:-4] + "..."
            except AttributeError:
                pass
            draw.text((x + 8, text_y + 56), test_str, font=font_sum, fill=INK_COLOR)

    # 4. Briefs strip y 848-1024 NAVY
    draw.rectangle([0, 848, 1024, 1024], fill=NAVY)
    font_bhead = get_font(13, bold=True)
    draw.text((12, 854), "MORE FROM 7 DECEMBER — GLOBAL BRIEFS", font=font_bhead, fill=GOLD)

    # Remaining stories (14 to 40) in 3 columns x 9 rows
    remaining_stories = [
        "Pope condemns attacks on Palestinian churches",
        "Bitcoin falls below $43,000 on encryption fears",
        "Gambians vote in presidential election",
        "Georgia beats Texas 34-17 for third straight SEC title",
        "Italy wins fourth straight Davis Cup in Bologna",
        "MLB locks out its players over salary cap",
        "Schumer to retire in 2028: 'It's time to pass the torch'",
        "Australia remembers Bondi shooting victims, almost one year on",
        "Sri Lanka arrests 120 in Chinese-backed scam crackdown",
        "US launches audit of H-1B visa, PERM programmes",
        "Nepal returns remains of 10 flood victims to families",
        "Market building collapses in Indonesia's East Java, 2 dead",
        "Surfer killed in suspected shark attack in south Australia",
        "Search for missing MH370 plane resumes, families say",
        "Meta says Australia social media ban hit 1.5M accounts",
        "Migrant boat sinks off Tunisia; 23 dead",
        "Nigeria Plateau attacks kill more than 30",
        "Papua New Guinea protests turn deadly with mass displacement",
        "Australia faces bushfire risk in heatwave",
        "Pretorius youngest to centuries in all three formats",
        "Suryakumar Yadav reaches 10,000 T20 runs",
        "Kim Jong Un visits China and meets Xi, securing support",
        "Israel's president tasks Eisenkot with forming government",
        "Hong Kong court convicts in Abby Choi murder",
        "Greece tax site taken offline by cyber-attack",
        "Cuba condemns leaflet plane over Havana",
        "Haiti forces retake gang stronghold district from Ti Lapli"
    ]

    col_xs = [12, 354, 696]
    max_w = 316
    start_ry = 878
    row_h = 13
    font_brief = get_font(11, bold=False)

    for i, s_text in enumerate(remaining_stories):
        col_idx = i // 9
        row_idx = i % 9
        if col_idx >= 3:
            break
        bx = col_xs[col_idx]
        by = start_ry + row_idx * row_h

        test_str = s_text
        try:
            while draw.textlength(test_str, font=font_brief) > max_w and len(test_str) > 3:
                test_str = test_str[:-4] + "..."
        except AttributeError:
            pass

        draw.text((bx, by), test_str, font=font_brief, fill=WHITE)

    font_footer = get_font(11, bold=True)
    draw.text((int(1024/2 - 170), 1008), "All stories first reported 6-7 December 2026", font=font_footer, fill=GOLD)

# ---------------------------------------------------------
# DRAW VARIANT 2 (SIX PANELS)
# ---------------------------------------------------------
def draw_variant2(img):
    draw = ImageDraw.Draw(img)

    # Top banner y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill=NAVY)
    font_banner = get_font(32, bold=True)
    draw.text((int(1024/2 - 305), 14), "MONDAY 7 DECEMBER 2026", font=font_banner, fill=GOLD)

    # 2x3 grid of six equal panels for stories 1-6
    # Grid: y from 74 to 1014 -> height 940, split into 3 rows (~306 each), 2 cols (~500 each)
    stories = [
        {"region": "United States", "head": "US military executes Fort Hood shooter by firing squad", "sum": "Nidal Hasan executed at Fort Hood, Texas, first US military execution in over 60 years.", "stype": "capitol"},
        {"region": "Pakistan", "head": "Militants attack Reko Diq mine; 8 hostages killed", "sum": "Gunmen seize Balochistan copper-gold camp with car bomb.", "stype": "building_smoke"},
        {"region": "Gaza", "head": "Israel kills Hamas military chief in Gaza strike", "sum": "Military confirms chief of Hamas armed wing eliminated.", "stype": "flames"},
        {"region": "Ukraine", "head": "Russian strikes hit Kyiv, Kaniv dam and Zaparizhzhia; 12 killed", "sum": "UK ambassador residence damaged amid heavy missile barrage.", "stype": "flames"},
        {"region": "China", "head": "China tests satellite-based missile interception", "sum": "Orbiting satellite used to try intercepting missile in brazen test.", "stype": "satellite"},
        {"region": "Iran", "head": "US F-16 crashes near Strait of Hormuz; pilot rescued", "sum": "Jet goes down near Hormuz; drone boat picks up pilot safely.", "stype": "jet"}
    ]

    cols = 2
    rows = 3
    x_start = 12
    y_start = 74
    cell_w = 494
    cell_h = 302
    gap_x = 12
    gap_y = 8

    for idx, st in enumerate(stories):
        c = idx % cols
        r = idx // cols
        x = x_start + c * (cell_w + gap_x)
        y = y_start + r * (cell_h + gap_y)

        # Panel background
        draw.rectangle([x, y, x + cell_w, y + cell_h], fill=WHITE, outline=NAVY, width=2)
        
        # Header chip & headline
        draw_chip(draw, x + 10, y + 10, st["region"], NAVY)
        
        font_head = get_font(15, bold=True)
        wrapped_head = wrap_text(draw, st["head"], font_head, cell_w - 20)
        draw_wrapped(draw, (x + 10, y + 42), wrapped_head[:2], font_head, INK_COLOR, 18)

        # One-line summary
        font_sum = get_font(12, bold=False)
        wrapped_sum = wrap_text(draw, st["sum"], font_sum, cell_w - 20)
        draw_wrapped(draw, (x + 10, y + 84), wrapped_sum[:1], font_sum, ACCENT_RED, 14)

        # Small geometric scene inside panel (bottom half, y + 108 to y + 292)
        s_y0 = y + 110
        s_y1 = y + 292
        stype = st["stype"]
        if stype == "capitol":
            sky_gradient(img, s_y0, s_y1, (40, 60, 90), (20, 30, 50))
            capitol_dome(draw, x + cell_w//2, s_y1 - 10, 45, GOLD)
        elif stype == "building_smoke":
            sky_gradient(img, s_y0, s_y1, (80, 40, 40), (30, 15, 15))
            building_row(draw, x + 40, s_y1 - 5, [40, 60, 50], [80, 110, 95], NAVY, GOLD)
            smoke_plume(draw, x + 120, s_y0 + 15, s_y1 - 10, 25, WHITE)
        elif stype == "flames":
            sky_gradient(img, s_y0, s_y1, (90, 30, 30), (40, 10, 10))
            flames(draw, x + cell_w//2 - 40, s_y1 - 10, 80)
        elif stype == "satellite":
            sky_gradient(img, s_y0, s_y1, (15, 15, 40), (40, 50, 90))
            satellite(draw, x + cell_w//2, s_y0 + 80, 40)
        elif stype == "jet":
            sky_gradient(img, s_y0, s_y1, (30, 70, 110), (15, 35, 55))
            jet(draw, x + cell_w//2, s_y0 + 80, 50, WHITE)
        else:
            sky_gradient(img, s_y0, s_y1, (50, 50, 50), (20, 20, 20))

# ---------------------------------------------------------
# DRAW VARIANT 3 (HEADLINE + BRIEFS)
# ---------------------------------------------------------
def draw_variant3(img):
    draw = ImageDraw.Draw(img)

    # Top date banner y 0-50 NAVY
    draw.rectangle([0, 0, 1024, 50], fill=NAVY)
    font_date = get_font(22, bold=True)
    draw.text((20, 12), "MONDAY 7 DECEMBER 2026 — GLOBAL EDITION", font=font_date, fill=GOLD)

    # Huge headline for story 1 across top (y 60 to 220)
    sky_gradient(img, 60, 230, (30, 40, 60), (10, 20, 30))
    font_huge = get_font(28, bold=True)
    story1_head = "US military executes Fort Hood shooter Nidal Hasan by firing squad"
    wrapped_huge = wrap_text(draw, story1_head, font_huge, 980)
    draw_wrapped(draw, (24, 75), wrapped_huge[:2], font_huge, WHITE, 36)
    
    font_huge_sub = get_font(15, bold=False)
    draw.text((24, 160), "First US military execution in more than 60 years takes place at Fort Hood, Texas.", font=font_huge_sub, fill=GOLD)
    
    # Red rule separator
    draw.rectangle([20, 238, 1004, 244], fill=ACCENT_RED)

    # Five horizontal brief rows for stories 2-6 (y 255 to 765)
    briefs = [
        {"region": "Pakistan", "head": "Militants attack Reko Diq mine; 8 hostages killed", "sum": "Gunmen seize Balochistan copper-gold camp with car bomb.", "stype": "building_smoke"},
        {"region": "Gaza", "head": "Israel kills Hamas military chief in Gaza strike", "sum": "Military confirms chief of Hamas armed wing eliminated in targeted strike.", "stype": "flames"},
        {"region": "Ukraine", "head": "Russian strikes hit Kyiv, Kaniv dam and Zaporizhzhia; 12 killed", "sum": "UK ambassador residence damaged amid heavy missile and drone barrage.", "stype": "flames"},
        {"region": "China", "head": "China tests satellite-based missile interception", "sum": "Orbiting satellite used to try intercepting ground missile in brazen test.", "stype": "satellite"},
        {"region": "Iran", "head": "US F-16 crashes near Strait of Hormuz; pilot rescued", "sum": "Jet goes down near Hormuz; drone boat safely picks up pilot.", "stype": "jet"}
    ]

    row_y = 255
    row_h = 98
    for b in briefs:
        draw.rectangle([20, row_y, 1004, row_y + row_h], fill=WHITE, outline=NAVY, width=1)
        
        # Left chip & headline
        draw_chip(draw, int(32), int(row_y + 12), b["region"], NAVY)
        
        font_bh = get_font(15, bold=True)
        draw.text((130, row_y + 10), b["head"], font=font_bh, fill=INK_COLOR)

        font_bs = get_font(13, bold=False)
        draw.text((130, row_y + 35), b["sum"], font=font_bs, fill=TEAL)

        # Small thumbnail scene on the right (x 820 to 994)
        thumb_x0 = 820
        thumb_x1 = 994
        thumb_y0 = row_y + 8
        thumb_y1 = row_y + row_h - 8
        stype = b["stype"]
        
        if stype == "building_smoke":
            sky_gradient(img, thumb_y0, thumb_y1, (80, 40, 40), (30, 15, 15))
            smoke_plume(draw, thumb_x0 + 80, thumb_y0 + 10, thumb_y1 - 5, 15, WHITE)
        elif stype == "flames":
            sky_gradient(img, thumb_y0, thumb_y1, (90, 30, 30), (40, 10, 10))
            flames(draw, thumb_x0 + 40, thumb_y1 - 5, 50)
        elif stype == "satellite":
            sky_gradient(img, thumb_y0, thumb_y1, (15, 15, 40), (40, 50, 90))
            satellite(draw, thumb_x0 + 87, thumb_y0 + 40, 25)
        elif stype == "jet":
            sky_gradient(img, thumb_y0, thumb_y1, (30, 70, 110), (15, 35, 55))
            jet(draw, thumb_x0 + 87, thumb_y0 + 40, 30, WHITE)
        else:
            sky_gradient(img, thumb_y0, thumb_y1, (50, 50, 50), (20, 20, 20))

        row_y += row_h + 8

    # Bottom strip with two ticker items from remaining stories (y 780 to 1024)
    draw.rectangle([0, 780, 1024, 1024], fill=NAVY)
    font_tick_title = get_font(14, bold=True)
    draw.text((20, 792), "ADDITIONAL DISPATCHES — 7 DECEMBER 2026", font=font_tick_title, fill=GOLD)

    tick_items = [
        "Truck fire in China expressway tunnel kills 26 (China) — Fujian highway tunnel disaster traps and kills 26 people.",
        "Trump names Mike Waltz White House press secretary (United States) — UN ambassador takes the post starting 1 January 2027."
    ]

    ty = 830
    for item in tick_items:
        draw.rectangle([20, ty, 1004, ty + 75], fill=(27, 48, 78), outline=GOLD, width=1)
        font_ti = get_font(14, bold=True)
        wrapped_ti = wrap_text(draw, item, font_ti, 960)
        draw_wrapped(draw, (35, ty + 24), wrapped_ti[:2], font_ti, WHITE, 20)
        ty += 90

# ---------------------------------------------------------
# MAIN DISPATCHER
# ---------------------------------------------------------
def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    img = Image.new("RGB", (1024, 1024), color=BG_COLOR)
    
    draw_fn = globals().get("draw_variant" + variant)
    if draw_fn:
        draw_fn(img)
    else:
        draw_variant1(img)
        
    filename = f"variant_{variant}.png"
    img.save(filename, "PNG")
    print(f"wrote {filename} 1024x1024 bytes {img.width * img.height}")

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
