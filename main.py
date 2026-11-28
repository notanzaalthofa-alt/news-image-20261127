#!/usr/bin/env python3
"""The World in One Day -- 27 November 2026 news poster.

Original pure-stdlib Python. Renders a 1024x1024 PNG news poster with
46 verified 27-Nov-2026 stories, a UTC timeline and a dotted world map.
Deterministic: no clock, no randomness, no network, no file reads.
Writes entry.png to MAKEFUN_OUTPUT_DIR (default /output) or ./entry.png.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG = (13, 21, 38)
PANEL = (22, 35, 58)
PANEL2 = (28, 44, 72)
INK = (235, 238, 245)
MUTED = (158, 172, 196)
GOLD = (242, 183, 5)
RED = (229, 72, 77)
GREEN = (46, 204, 113)
BLUE = (88, 166, 255)
TEAL = (45, 212, 191)
ORANGE = (255, 149, 0)
PURPLE = (188, 140, 255)
RULE = (58, 74, 104)
DOT = (96, 120, 160)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            self.px[base:base + w * 3] = bytes(c) * w

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def text(self, x, y, s, c, scale=1):
        cx = x
        for ch in s:
            g = FONT.get(ch.upper(), FONT['?'])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def wrap(self, s, max_w, scale=1):
        """Greedy word wrap; returns list of lines."""
        cw = 6 * scale
        max_chars = max(1, max_w // cw)
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                while len(word) > max_chars:
                    lines.append(word[:max_chars])
                    word = word[max_chars:]
                cur = word
        if cur:
            lines.append(cur)
        return lines


def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


# ---------------------------------------------------------------- stories
# (section, colour, [headlines]) -- every headline verified 27 Nov 2026.
SECTIONS = [
    ("GULF CRISIS", RED, [
        "HOUTHI DRONES DESTROY TWO OIL TANKS AT RAS TANURA, THE WORLD'S LARGEST CRUDE EXPORT TERMINAL",
        "TANKER BURNING IN THE STRAIT OF HORMUZ AFTER REPORTED MINE STRIKES",
        "HOUTHI STRIKE ON SAUDI ARAMCO'S JAZAN REFINERY KILLS ONE WORKER, HALTS SOME OPERATIONS",
        "KUWAIT INTERCEPTS IRANIAN DRONES; TWO ITALIAN TECHNICIANS KILLED IN THE ATTACK",
        "IRGC CLAIMS TWO TANKERS HIT MINES IN HORMUZ; US 'NEUTRALIZES' FREIGHTER IN GULF OF OMAN",
        "SAUDI COALITION HITS 50 HOUTHI TARGETS; TWO MISSILES INTERCEPTED OVER RIYADH",
    ]),
    ("UKRAINE WAR", ORANGE, [
        "RUSSIA FIRES 155 DRONES AT UKRAINE OVERNIGHT, 83 OF THEM JET-POWERED SHAHEDS; ONE KILLED IN ZAPORIZHZHIA",
        "UKRAINE HITS TRANSNEFT SITE IN BASHKORTOSTAN AND SLAVYANSK-ECO REFINERY IN KRASNODAR",
        "UKRAINE STRIKES EFREMOV RUBBER PLANT AND TARGETS NEAR ST PETERSBURG AND PSKOV",
        "ZELENSKYY WARNS RUSSIA IS READYING A NEW LARGE ATTACK ON ENERGY INFRASTRUCTURE",
        "NORTH KOREA TEMPORARILY HALTS ARMS SHIPMENTS TO RUSSIA, UKRAINIAN INTELLIGENCE SAYS",
        "UKRAINE DOWNS A RUSSIAN JET DRONE WITH A LASER FOR THE FIRST TIME",
        "UKRAINE RECEIVES REMAINS OF 250 FALLEN SOLDIERS IN A SWAP WITH RUSSIA",
        "LEAKED DEATH RECORDS SUGGEST NEARLY 500,000 RUSSIANS HAVE DIED IN UKRAINE SINCE 2022",
    ]),
    ("EUROPE", BLUE, [
        "EU LEADERS FAIL TO AGREE 2028-2034 BUDGET AND 45BN EURO UKRAINE LOAN AFTER 12 HOURS OF TALKS",
        "GERMANY PASSES 2027 BUDGET WITH ABOUT 12BN EUROS FOR UKRAINE",
        "PARTNERS PLEDGE 70M EUROS FOR UKRAINE LANDMINE CLEARANCE IN BRUSSELS",
        "US AUTHORIZES A $622M F-16 JET DEAL FOR UKRAINE",
        "ESTONIA WARNS OF AIR THREAT AND SCRAMBLES NATO JETS OVER POSSIBLE DRONE ACTIVITY",
        "RUSSIAN SABOTAGE INCIDENTS INCREASE ACROSS EUROPE, REPORTS SAY",
        "SPAIN ENDS ELECTION CAMPAIGN AS VOTERS HEAD TO THE POLLS; ARMY SENT TO EL HIERRO OVER MIGRATION",
    ]),
    ("AMERICAS", TEAL, [
        "TRUMP SAYS HE WOULD WELCOME PUTIN AT NEXT MONTH'S G20 SUMMIT IN FLORIDA",
        "TRUMP APPEARS TO SOFTEN WORDING OF JOINT NATO STATEMENT SHARED WITH ALLIANCE CHIEF RUTTE",
        "TRUMP TO VISIT PHOENIX ON DEC 4 FOR TSMC ARIZONA EXPANSION GROUNDBREAKING",
        "US ARMY DEPLOYS ITS FIRST LONG-RANGE HYPERSONIC WEAPON BATTERY, 'DARK EAGLE'",
        "NORSE ATLANTIC SUSPENDS ALL FLIGHTS AND PREPARES BANKRUPTCY FILING",
        "BRAZIL'S LULA PICKS BRADESCO CHAIRMAN TRABUCO AS NEXT FINANCE MINISTER",
    ]),
    ("ASIA & PACIFIC", PURPLE, [
        "NEW ZEALAND'S RULING COALITION FALLS ONE SEAT SHORT OF A MAJORITY IN FINAL COUNT",
        "TAIWAN HOLDS LOCAL ELECTIONS ON SATURDAY IN A TEST BEFORE THE 2028 PRESIDENTIAL RACE",
        "CHINA ISSUES FIVE-YEAR PLAN TO EXPAND NATIONAL DEFENSE EDUCATION THROUGH 2030",
        "CONGO EBOLA OUTBREAK PASSES 12,000 CASES AND 5,904 DEATHS",
        "KARACHI BUILDING COLLAPSE DEATH TOLL RISES TO SEVEN; 14 STILL MISSING",
        "CAIRO FUEL TANKER FIRE KILLS 31 AND INJURES 21; DRIVER DETAINED",
    ]),
    ("MARKETS & TECH", GREEN, [
        "BRENT CRUDE NEARS $98 AS GULF ATTACKS LIFT OIL TO ITS FIRST WEEKLY GAIN IN FOUR WEEKS",
        "STOCKS REBOUND: NASDAQ 100 FUTURES UP 2.9% AS AI TRADE RECOVERS AFTER THANKSGIVING",
        "CHINA SHARES SURGE AS STATE COUNCIL BACKS THE MARKET; STAR 50 SOARS 13.8%",
        "SAP TO CUT AT LEAST 10,000 JOBS, 9% OF ITS WORKFORCE, IN AI-ERA OVERHAUL",
        "NVIDIA CREDIT RATING PUT ON WATCH; CHIP SHIPMENTS TO SE ASIA HALTED, REPORTS SAY",
        "GOLD ADVANCES TO $3,644 AN OUNCE; SILVER SURGES 6.2%",
    ]),
    ("SPORT", GOLD, [
        "BOURNEMOUTH BEAT CELTA 2-1 WITH TEN MEN FOR A TENTH STRAIGHT WIN IN EUROPE",
        "MILAN RALLY FROM TWO DOWN TO BEAT OLYMPIACOS 4-2 IN THE EUROPA LEAGUE",
        "JUVENTUS THRASH OMONIA 4-1; VIKTORIA PLZEN STUN BENFICA 4-0",
        "CRYSTAL PALACE BEAT REAL SOCIEDAD 2-1 FOR THOMAS FRANK'S FIRST WIN",
        "LILLE END BAYERN MUNICH'S UNBEATEN RUN WITH A 2-1 CHAMPIONS LEAGUE WIN",
        "LIVERPOOL WIN 3-0 AT CLUB BRUGGE AS ISAK SCORES TWICE; REAL MADRID HIT PSV 5-1",
        "BESIKTAS MATCH HALTED 30 MINUTES AFTER FAN CLASHES WITH POLICE IN BATUMI",
    ]),
]

# (utc label, x fraction along timeline, headline)
TIMELINE = [
    ("00:02", 0.02, "EFREMOV PLANT HIT"),
    ("00:11", 0.10, "US STRIKE ON QESHM"),
    ("04:30", 0.24, "TANKER BURNING"),
    ("04:37", 0.32, "RAS TANURA HIT"),
    ("06:21", 0.44, "CHINA STOCKS SURGE"),
    ("~13:00", 0.58, "EU SUMMIT: NO DEAL"),
    ("~20:45", 0.78, "EUROPA LEAGUE WINS"),
    ("EVENING", 0.94, "BRENT NEARS $98"),
]

# Friday 27 Nov 2026 closes (shortened post-Thanksgiving session).
MARKET_STATS = [
    ("BRENT", "$95.27", "-1.35%", RED),
    ("S&P 500", "7,297.49", "+1.60%", GREEN),
    ("NASDAQ", "24,129.50", "+2.31%", GREEN),
    ("GOLD", "$3,650.00", "+3.23%", GREEN),
    ("SILVER", "$43.23", "+7.92%", GREEN),
    ("BITCOIN", "$59,818", "-1.56%", RED),
]

# (label, lat, lon) story locations for the dotted map.
MARKERS = [
    ("RAS TANURA", 26.6, 50.2),
    ("HORMUZ", 26.5, 56.3),
    ("GAZA", 31.5, 34.5),
    ("KYIV", 50.4, 30.5),
    ("BRUSSELS", 50.8, 4.4),
    ("WELLINGTON", -41.3, 174.8),
]

# Simplified continents as (lon, lat, rx, ry) ellipses for the dotted map.
LAND = [
    (-100, 50, 34, 17), (-95, 30, 15, 9), (-155, 63, 12, 7),
    (-42, 74, 10, 6), (-60, -15, 12, 22), (18, 5, 18, 28),
    (30, -20, 10, 12), (12, 52, 14, 8), (25, 60, 10, 6),
    (70, 55, 45, 15), (95, 25, 15, 12), (45, 25, 12, 8),
    (78, 20, 8, 10), (105, 35, 15, 10), (134, -25, 14, 8),
    (-2, 54, 3, 3), (140, 37, 5, 6), (-70, 40, 6, 8),
]


# ---------------------------------------------------------------- layout
def draw_map(cv, x0, y0, w, h):
    """Dotted world map (equirectangular, lat 90..-60) + story markers."""
    def px(lon, lat):
        return (x0 + int((lon + 180.0) / 360.0 * w),
                y0 + int((90.0 - lat) / 150.0 * h))
    step = 5
    for gy in range(y0 + 3, y0 + h - 2, step):
        lat = 90.0 - (gy - y0) / float(h) * 150.0
        for gx in range(x0 + 3, x0 + w - 2, step):
            lon = (gx - x0) / float(w) * 360.0 - 180.0
            for (clon, clat, rx, ry) in LAND:
                if ((lon - clon) / rx) ** 2 + ((lat - clat) / ry) ** 2 <= 1.0:
                    cv.disc(gx, gy, 1, DOT)
                    break
    for (label, lat, lon) in MARKERS:
        mx, my = px(lon, lat)
        cv.disc(mx, my, 4, RED)
        cv.disc(mx, my, 2, (255, 255, 255))
    cv.text(x0, y0 + h - 12, "RED DOTS: RAS TANURA - HORMUZ - GAZA - KYIV - BRUSSELS - WELLINGTON",
            MUTED, 1)


def draw_section(cv, x, y, w, title, colour, items, scale=1):
    """One section: coloured header + bulleted wrapped lines. Returns y."""
    cv.rect(x, y, 4, 16, colour)
    cv.text(x + 10, y + 4, title, colour, 1)
    cv.hline(x, y + 20, w, RULE, 1)
    y += 28
    for item in items:
        lines = cv.wrap(item, w - 14, scale)
        cv.text(x, y + 1, "-", GOLD, scale)
        for ln in lines:
            cv.text(x + 12, y, ln, INK, scale)
            y += 9
        y += 3
    return y


def render():
    cv = Canvas(W, H, BG)
    # outer frame
    cv.rect(0, 0, W, 4, GOLD)
    cv.rect(0, H - 4, W, 4, GOLD)

    # ---- header
    cv.text(24, 22, "THE WORLD IN ONE DAY", GOLD, 4)
    cv.text(24, 62, "FRIDAY 27 NOVEMBER 2026  -  46 VERIFIED STORIES  -  ONE IMAGE",
            INK, 2)
    cv.text(1024 - 24 - cv.text_w("NEWS POSTER", 2), 62, "NEWS POSTER", MUTED, 2)
    cv.hline(24, 92, 976, RULE, 2)

    # ---- lead panel
    cv.rect(24, 104, 976, 118, PANEL)
    cv.rect(24, 104, 6, 118, RED)
    cv.text(44, 116, "LEAD  -  GULF CRISIS", RED, 2)
    cv.text(44, 142, "HOUTHI DRONES HIT RAS TANURA,", INK, 3)
    cv.text(44, 172, "WORLD'S LARGEST OIL TERMINAL", INK, 3)
    cv.text(44, 202,
            "TWO TANKS DESTROYED  -  TANKER BURNING IN HORMUZ  -  BRENT NEARS $98",
            GOLD, 1)

    # ---- map panel (left) + markets panel (right)
    cv.rect(24, 236, 500, 196, PANEL)
    cv.text(36, 246, "WHERE IT HAPPENED", BLUE, 1)
    draw_map(cv, 36, 266, 476, 150)
    cv.rect(540, 236, 460, 196, PANEL)
    cv.text(556, 246, "MARKETS  -  FRIDAY CLOSE", GREEN, 1)
    my = 272
    for (name, val, chg, col) in MARKET_STATS:
        cv.text(556, my, name, MUTED, 1)
        cv.text(660, my, val, INK, 1)
        cv.text(820, my, chg, col, 1)
        my += 24
    cv.text(556, 412, "US MARKETS: SHORTENED POST-THANKSGIVING SESSION", MUTED, 1)

    # ---- story sections, two columns
    col_w = 480
    left_x, right_x = 24, 520
    top = 448
    # left column: Gulf, Ukraine, Europe
    y = top
    for title, colour, items in SECTIONS[:3]:
        y = draw_section(cv, left_x, y, col_w, title, colour, items)
        y += 10
    # right column: Americas, Asia & Pacific, Markets & Tech, Sport
    y = top
    for title, colour, items in SECTIONS[3:]:
        y = draw_section(cv, right_x, y, col_w, title, colour, items)
        y += 10

    # ---- UTC timeline (labels alternate above / below the line so
    # neighbouring points never collide; footer sits below them)
    ty = 936
    cv.hline(24, ty, 976, RULE, 2)
    tl_y = ty + 34
    cv.hline(40, tl_y, 944, RULE, 2)
    for i, (tlabel, frac, headline) in enumerate(TIMELINE):
        tx = 40 + int(frac * 944)
        cv.disc(tx, tl_y, 4, GOLD)
        tw = cv.text_w(tlabel, 1)
        hw = cv.text_w(headline, 1)
        if i % 2 == 0:  # above the line
            cv.text(tx - tw // 2, tl_y - 26, tlabel, GOLD, 1)
            cv.text(tx - hw // 2, tl_y - 15, headline, MUTED, 1)
        else:  # below the line
            cv.text(tx - tw // 2, tl_y + 8, tlabel, GOLD, 1)
            cv.text(tx - hw // 2, tl_y + 19, headline, MUTED, 1)

    # ---- footer
    cv.hline(24, 1004, 976, RULE, 1)
    cv.text(24, 1010,
            "SOURCES: AP - REUTERS - BBC - BLOOMBERG - KYIV POST - ANI - XINHUA - ALL STORIES DATED 27 NOV 2026",
            MUTED, 1)
    return cv


def main():
    cv = render()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, "entry.png")
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
