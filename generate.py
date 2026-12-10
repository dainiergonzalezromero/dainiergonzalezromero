#!/usr/bin/env python3
"""Genera las tarjetas SVG del perfil de GitHub (tema claro y oscuro).

Bloques:
  1. neofetch.svg  -> se escribe `neofetch`, aparece la bandera binaria y luego los datos
  2. terminal.svg  -> publicaciones por año con sus citas y citas por año (Google Scholar)
  3. monitor.svg   -> monitor de bioseñales (ECG, EEG, sEMG) con métricas académicas

Las estadísticas de GitHub se leen de la API si hay GITHUB_TOKEN (la Action lo pone solo).
Las de Google Scholar no tienen API: se actualizan a mano en SCHOLAR.
Solo usa la biblioteca estándar de Python.
"""
import datetime, html, json, math, os, random, urllib.request

USER = os.environ.get("USER_NAME", "dainiergonzalezromero")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg")
SCHOLAR = {"papers": 9, "citations": 29, "h": 3, "i10": 1, "top": 12}
# Google Scholar no tiene API: actualizar a mano (año, revista o congreso, título corto, citas)
PAPERS = [
    ("prep", "Elsevier", "RT-IoT task allocation & scheduling", 0),
    ("2026", "Future Internet", "Context-aware SDWN: AI-based QoS", 2),
    ("2025", "CLEI", "SDWN to support IoT applications", 0),
    ("2025", "UCAmI · Springer", "IoT groundwater monitoring", 0),
    ("2025", "RAIA", "SDWN considering QoS", 0),
    ("2024", "JATIT", "EEG features for motor-imagery BCI", 4),
    ("2024", "IEEE AmITIC", "Myocardial infarction: ECG + CNN", 9),
    ("2022", "Rev. 16 de Abril", "DiRES: student health journals", 2),
    ("2020", "Ing. Mecánica", "Upper-limb rehab exoskeleton", 12),
]
CITES_BY_YEAR = [(2022, 3), (2023, 4), (2024, 4), (2025, 14), (2026, 4)]
W = 985
e = html.escape

THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", border="#30363d", fg="#c9d1d9", muted="#6e7681", bold="#f0f6fc",
                 key="#ffa657", val="#a5d6ff", green="#3fb950", red="#ff7b72", blue="#58a6ff", purple="#d2a8ff",
                 track="#21262d", hash="#e3b341",
                 fb="#1f6feb", fw="#e6edf3", fr="#f85149", fs="#ffffff",
                 scope_bg="#050b08", scope_grid="#0c1f14", scope_border="#1d3326", scope_dim="#3d6b4f",
                 scope_card="#08140d", ecg="#39ff88", eeg="#56d4dd", emg="#ffd33d"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", border="#d0d7de", fg="#24292f", muted="#6e7781", bold="#1f2328",
                  key="#953800", val="#0a3069", green="#1a7f37", red="#cf222e", blue="#0969da", purple="#8250df",
                  track="#eaeef2", hash="#9a6700",
                  fb="#0969da", fw="#8c959f", fr="#cf222e", fs="#1f2328",
                  scope_bg="#f3faf5", scope_grid="#dcefe2", scope_border="#b7dcc3", scope_dim="#5b8a6c",
                  scope_card="#ffffff", ecg="#1a7f37", eeg="#0e7c86", emg="#9a6700"),
}
FONT = "font-family=\"ConsolasFallback,Consolas,'DejaVu Sans Mono','Liberation Mono',Menlo,monospace\""
FONTCSS = ("@font-face{src:local('Consolas'),local('Consolas Bold');font-family:'ConsolasFallback';"
           "font-display:swap;-webkit-size-adjust:109%;size-adjust:109%;}")


# ------------------------------------------------------------------ GitHub stats
def api(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None)
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def github_stats():
    s = {"repos": "?", "stars": "?", "followers": "?", "commits": "?", "contrib": "?"}
    try:
        u = api(f"https://api.github.com/users/{USER}")
        s["repos"], s["followers"] = u["public_repos"], u["followers"]
        repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
        s["stars"] = sum(r["stargazers_count"] for r in repos if not r["fork"])
    except Exception as ex:
        print("REST:", ex)
    if TOKEN:
        try:
            created = int(api(f"https://api.github.com/users/{USER}")["created_at"][:4])
            commits = 0
            for y in range(created, datetime.date.today().year + 1):
                q = ('query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t)'
                     '{totalCommitContributions restrictedContributionsCount contributionCalendar{totalContributions}}}}')
                d = api("https://api.github.com/graphql", {"query": q, "variables": {
                    "u": USER, "f": f"{y}-01-01T00:00:00Z", "t": f"{y}-12-31T23:59:59Z"}})
                c = d["data"]["user"]["contributionsCollection"]
                commits += c["totalCommitContributions"] + c["restrictedContributionsCount"]
                if y == datetime.date.today().year:
                    s["contrib"] = c["contributionCalendar"]["totalContributions"]
            s["commits"] = commits
        except Exception as ex:
            print("GraphQL:", ex)
    return s


# ------------------------------------------------------------------ helpers
def head(t, h, size=15, extra=""):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" {FONT} width="{W}px" height="{h}px" viewBox="0 0 {W} {h}" font-size="{size}px">',
            f'<style>{FONTCSS} text,tspan{{white-space:pre}} .k{{fill:{t["key"]}}} .v{{fill:{t["val"]}}} .c{{fill:{t["fg"]}}} '
            f'.m{{fill:{t["muted"]}}} .g{{fill:{t["green"]}}} .r{{fill:{t["red"]}}} .u{{fill:{t["blue"]}}} '
            f'.b{{fill:{t["bold"]};font-weight:bold}} .gb{{fill:{t["green"]};font-weight:bold}} .y{{fill:{t["hash"]}}} '
            '.cur{animation:blink 1s step-end infinite}@keyframes blink{50%{opacity:0}} '
            '.grow{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow 1.2s ease-out forwards}'
            '@keyframes grow{to{transform:scaleX(1)}}' + extra + '</style>']


def window(t, h, title):
    return [f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>',
            f'<path d="M12.5 .5h{W-25}a12 12 0 0 1 12 12V36H.5V12.5a12 12 0 0 1 12-12z" fill="{t["bar"]}"/>',
            '<circle cx="22" cy="18" r="6" fill="#ff5f56"/><circle cx="42" cy="18" r="6" fill="#ffbd2e"/>'
            '<circle cx="62" cy="18" r="6" fill="#27c93f"/>',
            f'<text x="{W/2}" y="23" text-anchor="middle" class="m" font-size="13px">{e(title)}</text>',
            f'<rect x="0" y="36" width="{W}" height="2" fill="{t["blue"]}"/><rect x="0" y="36" width="{W*.18:.0f}" height="2" fill="{t["red"]}"/>']


def show(begin):  # reveal an element at a given time (SMIL, works inside <img> on GitHub)
    return f'<set attributeName="opacity" to="1" begin="{begin:.2f}s" fill="freeze"/>'


def prompt_spans():
    return '<tspan class="g">dainier@icic-uns</tspan><tspan class="c">:</tspan><tspan class="u">~</tspan><tspan class="c">$ </tspan>'


def typed(cmd, t0, speed=0.055):
    """Command typed char by char: each tspan becomes visible at its own time."""
    spans = ''.join(f'<tspan fill-opacity="0">{e(ch)}<set attributeName="fill-opacity" to="1" '
                    f'begin="{t0+i*speed:.2f}s" fill="freeze"/></tspan>' for i, ch in enumerate(cmd))
    return spans, t0 + len(cmd) * speed


def kv_line(key, value, width):
    parts = key.split('.')
    k = '</tspan><tspan class="c">.</tspan><tspan class="k">'.join(parts)
    dots = max(1, width - 2 - len(key) - 3 - len(str(value)))
    return (f'<tspan class="m">. </tspan><tspan class="k">{k}</tspan><tspan class="c">:</tspan>'
            f'<tspan class="m"> {"." * dots} </tspan><tspan class="v">{e(str(value))}</tspan>')


def stat_pair(items, width):
    """Several key/value pairs on one line, separated by |."""
    seg_w = (width - 2 - 3 * (len(items) - 1)) // len(items)
    out = '<tspan class="m">. </tspan>'
    for i, (k, v) in enumerate(items):
        dots = max(1, seg_w - len(k) - 3 - len(str(v)))
        out += (f'<tspan class="k">{k}</tspan><tspan class="c">:</tspan><tspan class="m"> {"." * dots} </tspan>'
                f'<tspan class="v">{v}</tspan>')
        if i < len(items) - 1:
            out += '<tspan class="c"> | </tspan>'
    return out


# ------------------------------------------------------------------ 1. neofetch
def neofetch(t, st):
    WIDTH = 54
    rows = [
        ('h', 'dainier@icic-uns'),
        ('kv', 'OS', 'Ubuntu Linux, Windows 11'),
        ('kv', 'Career', 'Telecommunications & Electronics Eng.'),
        ('kv', 'Host', 'ICIC (UNS-CONICET), Argentina'),
        ('kv', 'Kernel', 'PhD · Cognitive IoT + SDN'),
        ('kv', 'Shell', 'AI lecturer @ UEM · TA @ UNS'),
        ('kv', 'IDE', 'VS Code, Jupyter, MATLAB'),
        ('blank',),
        ('kv', 'Languages.Code', 'Python, C++, C, MATLAB, Dart'),
        ('kv', 'Languages.Markup', 'LaTeX, HTML, CSS, YAML'),
        ('kv', 'Languages.Real', 'Spanish, English'),
        ('blank',),
        ('kv', 'Research.Networks', 'SDN, IEEE 802.11e, NS-3'),
        ('kv', 'Research.RealTime', 'ILP, heuristics, Edge-Fog-Cloud'),
        ('kv', 'Research.BioAI', 'EEG, sEMG, ECG, wavelet CNNs'),
        ('sec', 'Contact'),
        ('kv', 'Email', 'dainier.gonzalez@cs.uns.edu.ar'),
        ('kv', 'Web', 'dainiergonzalezromero.github.io'),
        ('kv', 'ORCID', '0000-0002-2932-4389'),
        ('sec', 'GitHub Stats'),
        ('raw', stat_pair([('Repos', st['repos']), ('Stars', st['stars']), ('Followers', st['followers'])], WIDTH)),
        ('raw', stat_pair([('Commits', st['commits']), (f'Contributions {datetime.date.today().year}', st['contrib'])], WIDTH)),
    ]
    LH, top = 20.4, 92
    R = 24
    H = int(top + LH * (max(len(rows), R) + 1) + 18)
    o = head(t, H) + window(t, H, 'dainier@icic-uns: ~ — neofetch')
    # prompt + typed command
    spans, t1 = typed('neofetch', 0.5, 0.09)
    o.append(f'<text x="20" y="64">{prompt_spans()}<tspan class="c">{spans}</tspan></text>')
    # binary Cuban flag, row by row
    random.seed(1959)
    R, C = 24, 40
    tip = C * 0.62
    tflag = t1 + 0.35
    for r in range(R):
        cy = (R - 1) / 2
        half = (1 - abs(r - cy) / (R / 2)) * tip
        stripe = int(r * 5 / R)
        cells = []
        for c in range(C):
            dx, dy = abs(c - tip * 0.34) / 2.2, abs(r - cy)
            if c < half and dx + dy <= 2.2 and not (dx > 1.3 and dy > 0.6):
                cells.append(('fs', '*'))
            elif c < half:
                cells.append(('fr', '#'))
            else:
                cells.append(('fb' if stripe % 2 == 0 else 'fw', random.choice('01')))
        spans, cur, buf = '', None, ''
        for cls, ch in cells + [(None, '')]:
            if cls != cur:
                if buf:
                    bold = ' font-weight="bold"' if cur == 'fs' else ''
                    spans += f'<tspan fill="{t[cur]}"{bold}>{buf}</tspan>'
                cur, buf = cls, ''
            buf += ch
        o.append(f'<text x="20" y="{top + r * LH:.1f}" opacity="0">{show(tflag + r * 0.045)}{spans}</text>')
    # data, line by line
    X = 425
    tdata = tflag + R * 0.045 + 0.3
    for i, r in enumerate(rows):
        y = top + i * LH
        if r[0] == 'h':
            body = f'<tspan class="b">{r[1]}</tspan><tspan class="c"> {"-" * (WIDTH - len(r[1]) - 1)}</tspan>'
        elif r[0] == 'sec':
            body = f'<tspan class="b">- {r[1]}</tspan><tspan class="c"> {"-" * (WIDTH - len(r[1]) - 3)}</tspan>'
        elif r[0] == 'blank':
            body = '<tspan class="m">. </tspan>'
        elif r[0] == 'kv':
            body = kv_line(r[1], r[2], WIDTH)
        else:
            body = r[1]
        o.append(f'<text x="{X}" y="{y:.1f}" opacity="0">{show(tdata + i * 0.08)}{body}</text>')
    tend = tdata + len(rows) * 0.08 + 0.3
    y = top + max(len(rows), R) * LH + 6
    o.append(f'<text x="20" y="{y:.1f}" opacity="0">{show(tend)}{prompt_spans()}<tspan class="c cur">█</tspan></text>')
    o.append('</svg>')
    return '\n'.join(o), tend


# ------------------------------------------------------------------ 2. publications & citations
def terminal(t, t0):
    """Starts at t0 (when the neofetch card ends). Bars are scaled to the total citations."""
    total = SCHOLAR["citations"]
    LH, top = 24, 64
    n = 1 + 1 + len(PAPERS) + 1 + len(CITES_BY_YEAR) + 1 + 1
    H = top + LH * n + 4
    o = head(t, H) + window(t, H, 'dainier@icic-uns: ~/papers')
    o.append(f'<text x="20" y="{top}" opacity="1">{prompt_spans()}<tspan class="c cur"><set attributeName="opacity" to="0" begin="{t0:.2f}s" fill="freeze"/>█</tspan></text>')
    tt, y = t0 + 0.2, top
    BX, BW = 650, 250

    def cmd(text, tt, y):
        spans, tend = typed(text, tt + 0.1, 0.04)
        o.append(f'<text x="20" y="{y}" opacity="0">{show(tt)}{prompt_spans()}<tspan class="c">{spans}</tspan></text>')
        return tend + 0.35

    def bar(y, val, col, tt):
        w = BW * val / total
        return (f'<rect x="{BX}" y="{y-11}" width="{BW}" height="11" rx="3" fill="{t["track"]}"/>'
                + (f'<rect class="grow" style="animation-delay:{tt:.2f}s" x="{BX}" y="{y-11}" width="{w:.1f}" height="11" rx="3" fill="{t[col]}"/>' if val else '')
                + f'<text x="{BX+BW+12}" y="{y}" class="{"v" if val else "m"}">{val}</text>')

    tt = cmd('ls ~/papers --sort=year --show=cites', tt, y); y += LH
    o.append(f'<text y="{y}" opacity="0" class="m">{show(tt)}<tspan x="20">YEAR</tspan><tspan x="76">VENUE</tspan>'
             f'<tspan x="240">TITLE</tspan><tspan x="{BX}">CITES (scale = {total} total)</tspan></text>')
    tt += 0.15; y += LH
    for yr, venue, title, c in PAPERS:
        col = 'green' if c >= 9 else ('blue' if c >= 4 else 'purple')
        o.append(f'<g opacity="0">{show(tt)}<text y="{y}"><tspan x="20" class="{"m" if yr == "prep" else "y"}">{yr}</tspan>'
                 f'<tspan x="76" class="k">{e(venue)}</tspan><tspan x="240" class="c">{e(title)}</tspan></text>{bar(y, c, col, tt)}</g>')
        tt += 0.14; y += LH
    tt += 0.3
    tt = cmd('scholar --citations --by-year', tt, y); y += LH
    for yr, c in CITES_BY_YEAR:
        o.append(f'<g opacity="0">{show(tt)}<text x="20" y="{y}"><tspan class="y">{yr}</tspan>'
                 f'<tspan class="m">  {"·" * 3}</tspan></text>{bar(y, c, "green" if c == max(v for _, v in CITES_BY_YEAR) else "blue", tt)}'
                 f'<text x="76" y="{y}" class="c">{"citations received in " + str(yr)}</text></g>')
        tt += 0.22; y += LH
    o.append(f'<text x="20" y="{y}" opacity="0">{show(tt)}<tspan class="gb">✓ </tspan><tspan class="c">total </tspan>'
             f'<tspan class="gb">{total}</tspan><tspan class="c"> citations · h-index </tspan><tspan class="gb">{SCHOLAR["h"]}</tspan>'
             f'<tspan class="c"> · i10-index </tspan><tspan class="gb">{SCHOLAR["i10"]}</tspan><tspan class="m">   (Google Scholar)</tspan></text>')
    tt += 0.4; y += LH
    o.append(f'<text x="20" y="{y}" opacity="0">{show(tt)}{prompt_spans()}<tspan class="c cur">█</tspan></text>')
    o.append('</svg>')
    return '\n'.join(o), tt


# ------------------------------------------------------------------ 3. bio-signal monitor
def monitor(t, t0):
    H = 470
    extra = ('.trace{stroke-dasharray:1500;stroke-dashoffset:1500;animation:draw 3.2s linear infinite}'
             '.trace2{stroke-dasharray:1500;stroke-dashoffset:1500;animation:draw 4.4s linear infinite}'
             '@keyframes draw{to{stroke-dashoffset:0}}'
             '.rec{animation:rec 1s step-end infinite}@keyframes rec{50%{opacity:.2}}')
    o = head(t, H, 14, extra)
    o.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{t["scope_bg"]}" stroke="{t["scope_border"]}"/>')
    x0, x1, y0, y1 = 20, 640, 50, H - 60
    for x in range(x0, x1 + 1, 20):
        o.append(f'<line x1="{x}" x2="{x}" y1="{y0}" y2="{y1}" stroke="{t["scope_grid"]}"/>')
    for y in range(y0, y1 + 1, 20):
        o.append(f'<line x1="{x0}" x2="{x1}" y1="{y}" y2="{y}" stroke="{t["scope_grid"]}"/>')
    o.append(f'<text x="20" y="32" class="b">dainier@icic-uns</text>'
             f'<text x="175" y="32" fill="{t["scope_dim"]}">· bio-signal monitor · ECG · EEG · sEMG</text>')
    o.append(f'<text x="940" y="32" text-anchor="end" fill="{t["scope_dim"]}" font-size="12px">STANDBY'
             f'<set attributeName="opacity" to="0" begin="{t0:.2f}s" fill="freeze"/></text>')
    o.append(f'<g opacity="0">{show(t0)}<circle class="rec" cx="955" cy="27" r="6" fill="{t["red"]}"/>'
             f'<text x="940" y="32" text-anchor="end" fill="{t["red"]}" font-size="12px">REC</text></g>')

    def path(pts):
        return 'M' + ' L'.join(f'{a:.0f},{b:.1f}' for a, b in pts)

    def ecg(yb):
        beat = [(0, 0), (18, 0), (24, -6), (30, 0), (40, 0), (44, 8), (48, -60), (52, 22), (56, 0), (70, 0), (82, -12), (96, 0), (110, 0)]
        pts, x = [], x0
        while x < x1:
            pts += [(x + dx, yb + dy) for dx, dy in beat if x + dx <= x1]
            x += 110
        return path(pts)

    def eeg(yb):
        return path([(x0 + i, yb + 10 * math.sin(i / 9) + 6 * math.sin(i / 3.7 + 1) + 4 * math.sin(i / 1.9))
                     for i in range(0, x1 - x0 + 1, 3)])

    def semg(yb):
        rnd = random.Random(7)
        return path([(x0 + i, yb + rnd.uniform(-22, 22) * (1 if 90 < i % 200 < 160 else .15))
                     for i in range(0, x1 - x0 + 1, 3)])

    chans = [('ECG  lead II', ecg(150), t['ecg'], 'trace', 92),
             ('EEG  C3', eeg(265), t['eeg'], 'trace2', 222),
             ('sEMG biceps', semg(360), t['emg'], 'trace', 318)]
    for name, d, col, cls, ly in chans:
        o.append(f'<g opacity="0">{show(t0)}<path d="{d}" fill="none" stroke="{col}" stroke-opacity=".18" stroke-width="1.5"/>'
                 f'<path class="{cls}" style="animation-delay:{t0:.2f}s" d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>'
                 f'<text x="28" y="{ly}" fill="{col}" font-size="13px">{name}</text></g>')
    reads = [('PUBLICATIONS', SCHOLAR['papers'], t['ecg'], 'journals + conferences'),
             ('CITATIONS', SCHOLAR['citations'], t['eeg'], f"h-index {SCHOLAR['h']} · i10 {SCHOLAR['i10']}"),
             ('TOP PAPER', SCHOLAR['top'], t['emg'], 'cites · exoskeleton paper'),
             ('SIGNALS', 3, t['ecg'], 'ECG · EEG · sEMG')]
    rx = 668
    for i, (k, v, c, s) in enumerate(reads):
        y = 70 + i * 92
        o.append(f'<rect x="{rx}" y="{y-20}" width="297" height="80" rx="8" fill="{t["scope_card"]}" stroke="{t["scope_border"]}"/>')
        o.append(f'<text x="{rx+14}" y="{y}" fill="{c}" font-size="12px">{k}</text>')
        o.append(f'<g opacity="0">{show(t0 + 0.4 + i * 0.3)}<text x="{rx+14}" y="{y+40}" fill="{c}" font-size="38px" font-weight="bold">{v}</text>'
                 f'<text x="{rx+283}" y="{y+40}" fill="{t["scope_dim"]}" font-size="12px" text-anchor="end">{e(s)}</text></g>')
    o.append(f'<text x="20" y="{H-28}"><tspan fill="{t["scope_dim"]}">$ </tspan>'
             f'<tspan fill="{t["ecg"]}">python · pytorch · tensorflow · scikit-learn</tspan>'
             f'<tspan fill="{t["scope_dim"]}"> · </tspan><tspan fill="{t["eeg"]}">wavelets · CNNs</tspan>'
             f'<tspan fill="{t["scope_dim"]}"> · </tspan><tspan fill="{t["emg"]}">MATLAB · embedded C</tspan></text>')
    o.append(f'<rect x="1" y="{H-12}" width="{W-2}" height="2" fill="{t["blue"]}"/><rect x="1" y="{H-12}" width="{W*.18:.0f}" height="2" fill="{t["red"]}"/>')
    o.append('</svg>')
    return '\n'.join(o)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    stats = github_stats()
    print("stats:", stats)
    for name, th in THEMES.items():
        nf, t1 = neofetch(th, stats)
        tm, t2 = terminal(th, t1 + 0.6)
        mo = monitor(th, t2 + 0.6)
        for block, svg in (("neofetch", nf), ("terminal", tm), ("monitor", mo)):
            with open(os.path.join(OUT, f"{block}_{name}.svg"), "w", encoding="utf-8") as f:
                f.write(svg)
    print("ok")
