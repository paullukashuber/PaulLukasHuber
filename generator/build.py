"""Draws the pictures in ../assets. See README.md in this folder."""
import base64, io, json, pathlib
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image
ROOT = pathlib.Path(__file__).parent

# ---- content: change this when a project or tool is added ----
NAME = {"signalbox": "Signalbox", "triage": "MANV Triage Simulator", "qr": "QR-Code Generator", "moodle": "Moodle on Azure", "rdr": "RDR2 RP file generator", "tfg": "TFG Companion", "zoomed": "Zoomed"}
TIMELINE = [("2024", ["First Python projects"]), ("2025", ["Moodle on Azure", "QR-Code Generator", "RDR2 RP file generator"]), ("2026", ["MANV Triage Simulator", "Signalbox", "TFG Companion", "Zoomed"])]
WORK = [("Citrix", None), ("Azure", None), ("Terraform", "terraform"), ("Windows Server", None), ("Active Directory", None)]
SIDE = [("Java", "java"), ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("React", "react"), ("three.js", "threejs"), ("Tailwind CSS", "tailwindcss"), ("Vite", "vite"), ("Fastify", "fastify"), ("PostgreSQL", "postgresql"), ("Docker", "docker"), ("Python", "python")]
TOOLS_ALT = "At work: "+", ".join(n for n, _ in WORK)+". In my own projects: "+", ".join(n for n, _ in SIDE)

# ---- drawing helpers ----
@lru_cache(None)
def font(w):
    f = instantiateVariableFont(TTFont(ROOT/"font/latin.woff2"), {"wght": w})
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
def width(s, size, w):
    f, g, c, u = font(w); return sum(g[c[ord(ch)]].width for ch in s)*size/u
def text(s, x, y, size, fill, w=600, anchor="start", extra=""):
    """Text as outlines, so it looks the same everywhere (README images cannot load fonts)."""
    f, g, c, u = font(w); k = size/u
    x -= {"start": 0, "middle": .5, "end": 1}[anchor]*width(s, size, w)
    pen = SVGPathPen(g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        gl = g[c[ord(ch)]]; gl.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gl.width*k
    return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'
@lru_cache(None)
def shot(k, w):
    im = Image.open(ROOT/f"shots/{k}.png").convert("RGB"); im = im.resize((w, round(w*im.height/im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=80, optimize=True); return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
def img(k, x, y, w, h, r=0, extra="", res=2):
    i = f"c{k}{int(x)}{int(y)}"
    return f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath><image href="{shot(k, int(w*res))}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" clip-path="url(#{i})" {extra}/>'
ICON = dict(l.split(" ", 1) for l in (ROOT/"icons.txt").read_text().splitlines())
def icon(n, x, y, s, fill): return f'<path transform="translate({x} {y}) scale({s/24})" d="{ICON[n]}" fill="{fill}"/>'
def svg(w, h, title, body, css=""):
    st = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>{st}{body}</svg>'
def languages():
    t = json.loads((ROOT/"languages.json").read_text())
    tot = sum(t.values()); top = sorted(t.items(), key=lambda i: -i[1])[:5]; rest = tot-sum(v for _, v in top)
    L = top+[("Other", rest)]; raw = [v/tot*100 for _, v in L]; out = [int(r) for r in raw]
    for i in sorted(range(len(L)), key=lambda i: out[i]-raw[i])[:100-sum(out)]: out[i] += 1  # whole percentages that add up to 100
    assert sum(out) == 100; return [(n, p) for (n, _), p in zip(L, out)]

# ---- the pictures ----
def th(d): return dict(win="#1f2630", bar="#2b3442", fg="#f0f4f8", mut="#a3afbd", line="#3a4556", acc="#ffb454", tile="#2b3442") if d else dict(win="#ffffff", bar="#e9eef2", fg="#17212b", mut="#5a6876", line="#d5dde4", acc="#0b7a75", tile="#eef3f6")
def wall(w, h, d, r=20):
    sky = ("#0b1a33", "#27406b", "#5b5f8f") if d else ("#8fd0e8", "#cdeaf0", "#ffe3bd")
    hills = ("#1b3352", "#142841", "#0d1c30") if d else ("#5fb0a8", "#2f8f8b", "#116a6b")
    b = f'<clipPath id="r"><rect width="{w}" height="{h}" rx="{r}"/></clipPath><linearGradient id="s" x2="0" y2="1"><stop stop-color="{sky[0]}"/><stop offset=".6" stop-color="{sky[1]}"/><stop offset="1" stop-color="{sky[2]}"/></linearGradient><g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#s)"/>'
    b += f'<circle cx="{w*.78}" cy="{h*.3}" r="{h*.13}" fill="{"#f3f0dc" if d else "#fff6d8"}"/>'
    for i, c in enumerate(hills):
        y = h*(.55+.13*i); b += f'<path d="M0 {y}C{w*.2} {y-h*.22+i*20} {w*.35} {y+h*.1} {w*.55} {y-h*.06}S{w*.85} {y-h*.2} {w} {y+h*.03 if i%2 else y-h*.1}V{h}H0z" fill="{c}"/>'
    return b
def win(x, y, w, h, t, body, d, size=22, bar=46):
    c = th(d); cx = x+w-24
    return f'''<rect x="{x-1}" y="{y+8}" width="{w+2}" height="{h}" rx="13" fill="#000" opacity=".22"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{c["win"]}" stroke="{c["line"]}" stroke-width="{3 if d else 0}"/><path d="M{x} {y+bar}V{y+12}a12 12 0 0 1 12-12H{x+w-12}a12 12 0 0 1 12 12V{y+bar}z" fill="{c["bar"]}"/>{text(t, x+20, y+bar/2+size*.35, size, c["fg"], 600)}<path d="M{cx-6} {y+bar/2-6}l12 12m0-12l-12 12M{cx-42} {y+bar/2-6}h12v12h-12zM{cx-78} {y+bar/2}h12" stroke="{c["mut"]}" stroke-width="2" fill="none"/>{body}'''
def app(k, x, y, s, c):  # small line-drawn app icons
    g = {"citrix": '<rect x="2" y="3" width="13" height="10" rx="2"/><rect x="9" y="10" width="13" height="10" rx="2"/>', "azure": '<path d="M7 19a5 5 0 0 1 0-10 6 6 0 0 1 11.500 1.500A4.300 4.300 0 0 1 18 19z"/>', "server": '<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.500h.1M7 17.500h.1"/>', "dir": '<rect x="8" y="2" width="8" height="6" rx="1"/><rect x="2" y="16" width="7" height="6" rx="1"/><rect x="15" y="16" width="7" height="6" rx="1"/><path d="M12 8v4M5.500 16v-4h13v4"/>', "folder": '<path d="M2 6a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z"/>', "grid": '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z"/>', "mail": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M3 7l9 7 9-7"/>', "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'}
    return f'<g transform="translate({x} {y}) scale({s/24})" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{g[k]}</g>'
def hero(d):
    c = th(d)
    css = "@keyframes p{0%{opacity:0;transform:translateY(22px)}100%{opacity:1;transform:none}}.p{animation:p .6s cubic-bezier(.2,.8,.2,1) backwards}@keyframes m{0%{transform:translate(-300px,130px)}100%{transform:none}}.m{animation:m 1.6s cubic-bezier(.4,0,.2,1) .4s backwards}"
    b = wall(880, 420, d)
    body = text("Paul-Lukas", 62, 152, 54, c["fg"], 700)+text("Huber", 62, 210, 54, c["fg"], 700)+text("Test System Engineer", 63, 262, 27, c["fg"], 600)+text("Hannover, Germany", 63, 297, 24, c["mut"], 500)
    b += f'<g class="p" style="animation-delay:.1s">{win(34, 42, 410, 284, "Welcome", body, d, 20, 42)}</g>'
    rows = "".join(app("folder", 492, 95+i*45, 26, c["acc"])+text(n, 532, 116+i*45, 24, c["fg"], 500) for i, n in enumerate(("TFG Companion", "Signalbox", "Triage Simulator", "Zoomed", "QR-Code Generator")))
    b += f'<g class="p" style="animation-delay:1.7s">{win(470, 42, 376, 284, "My projects", rows, d, 20, 42)}</g>'
    b += f'<rect y="372" width="880" height="48" fill="{c["bar"]}"/>'+"".join(app(k, 305+i*61, 382, 26, c["fg"] if i else c["acc"])+(f'<rect x="{307+i*61}" y="413" width="22" height="4" rx="2" fill="{c["acc"]}"/>' if i in (1, 2) else "") for i, k in enumerate(("grid", "user", "folder", "server", "mail")))
    b += '<g class="m"><path d="M444 392v26l7-6 5 11 5-2-5-11h9z" transform="translate(0 -4)" fill="#fff" stroke="#17212b" stroke-width="2" stroke-linejoin="round"/></g>'
    return svg(880, 420, "A desktop with a welcome window reading Paul-Lukas Huber, Test System Engineer, Hannover, Germany, next to a folder with my projects", b+"</g>", css)
def bar(t, k):
    def f(d):
        c = th(d)
        return svg(880, 60, t, f'<path d="M0 60V12a12 12 0 0 1 12-12H868a12 12 0 0 1 12 12V60z" fill="{c["bar"]}"/><rect y="57" width="880" height="3" fill="{c["acc"]}"/>'+app(k, 20, 13, 31, c["acc"])+text(t, 66, 39, 32, c["fg"], 700)+f'<path d="M842 21l12 12m0-12l-12 12M806 21h12v12h-12zM770 27h12" stroke="{c["mut"]}" stroke-width="2" fill="none"/>')
    return f
def panel(k):
    t = {"signalbox": "Signalbox", "triage": "Triage Simulator", "tfg": "TFG Companion"}[k]
    return lambda d: svg(880, 430, NAME[k], wall(880, 430, d)+win(60, 24, 760, 380, t, img(k, 60, 64, 760, 340), d, 22, 40)+"</g>")
def colours(d): return f'<rect x="28" y="54" width="183" height="206" fill="#1f2937"/>'+img("qrc", 34, 74, 172, 166)+img("qr", 211, 54, 181, 206)
def small(k, body): return lambda d: svg(420, 280, NAME[k], wall(420, 280, d, 14)+win(28, 20, 364, 240, {"rdr": "File generator"}.get(k, NAME[k]), body(d), d, 18, 34)+"</g>")
def shot1(k): return lambda d: img(k, 28, 54, 364, 206)
def zoomview(d):
    lab = lambda t, x: f'<rect x="{x}" y="64" width="{width(t, 18, 600)+18:.0f}" height="28" rx="6" fill="#17212b"/>'+text(t, x+9, 84, 18, "#ffffff", 600)
    return img("z1", 28, 54, 181, 206)+img("z4", 211, 54, 181, 206)+lab("No zoom", 38)+lab("4x", 221)
def resources(d):
    c = th(d); return "".join(f'<rect x="{42+i%2*171}" y="{66+i//2*94}" width="165" height="86" rx="9" fill="{c["tile"]}"/>'+app(k, 56+i%2*171, 78+i//2*94, 26, c["acc"])+text(n, 56+i%2*171, 136+i//2*94, 20, c["fg"], 600) for i, (k, n) in enumerate((("server", "VM"), ("folder", "Storage"), ("grid", "Database"), ("dir", "Network"))))
def tools(d):
    c = th(d); body = ""; kinds = {"Citrix": "citrix", "Azure": "azure", "Windows Server": "server", "Active Directory": "dir"}; y = 100
    for label, items in (("At work", WORK), ("In my own projects", SIDE)):
        body += text(label, 52, y, 23, c["fg"], 700); y += 16
        for i, (n, ic) in enumerate(items):
            X, Y = 52+(i % 3)*262, y+(i//3)*64
            body += f'<rect x="{X}" y="{Y}" width="252" height="54" rx="9" fill="{c["tile"]}"/>'+(icon(ic, X+15, Y+14, 26, c["acc"]) if ic else app(kinds[n], X+15, Y+14, 26, c["acc"]))+text(n, X+55, Y+35, 23, c["fg"], 500)
        y += (len(items)+2)//3*64+36
    H = y-40
    return svg(880, H+44, "Toolbox. "+TOOLS_ALT, wall(880, H+44, d)+win(30, 22, 820, H-4, "All apps", body, d, 20, 42)+"</g>")
def frame(h, t, title, body, d, css=""):
    return svg(880, h+14, title, win(2, 2, 876, h, t, body, d, 20, 42)+f'<rect x="2" y="2" width="876" height="{h}" rx="12" fill="none" stroke="{th(d)["line"]}" stroke-width="2"/>', css)
def usage(d):
    c = th(d); L = languages(); body = ""; css = "@keyframes w{from{transform:scaleX(0)}}.w{transform-box:fill-box;transform-origin:left;animation:w 1.2s cubic-bezier(.2,.8,.2,1) backwards}"
    for i, (n, p) in enumerate(L):
        Y = 60+i*42
        body += text(n, 26, Y+23, 23, c["fg"], 500)+f'<rect x="190" y="{Y+6}" width="590" height="18" rx="5" fill="{c["tile"]}"/><rect class="w" style="animation-delay:{i*.12}s" x="190" y="{Y+6}" width="{p*5.9:.0f}" height="18" rx="5" fill="{c["acc"]}"/>'+text(f"{p:.0f}%", 854, Y+23, 23, c["fg"], 600, "end")
    return frame(68+len(L)*42, "Languages in my public repositories", "Languages in my public repositories: "+", ".join(f"{n} {p:.0f}%" for n, p in L), body, d, css)
def files(d):
    c = th(d); body = ""; rows = [(s, yr) for yr, it in TIMELINE[::-1] for s in it[::-1]]
    for i, (s, yr) in enumerate(rows):
        y = 48+i*46; body += app("folder", 26, y+11, 26, c["acc"])+text(s, 68, y+32, 23, c["fg"], 500)+text(yr, 854, y+32, 23, c["mut"], 500, "end")+(f'<path d="M22 {y+46}h836" stroke="{c["line"]}" stroke-width="1"/>' if i < len(rows)-1 else "")
    return frame(52+len(rows)*46, "Newest first", "Projects by year: "+", ".join(f"{s} {yr}" for s, yr in rows), body, d)
art = {"hero": hero, "about": bar("About me", "user"), "work": bar("My projects", "folder"), "tfg": panel("tfg"), "signalbox": panel("signalbox"), "triage": panel("triage"), "zoomed": small("zoomed", zoomview), "qr": small("qr", colours), "moodle": small("moodle", resources), "rdr": small("rdr", shot1("rdr")), "toolbox": bar("Toolbox", "grid"), "tools": tools, "usage": usage, "older": bar("Project folder", "folder"), "files": files, "game": bar("Snake", "grid"), "hello": bar("New message", "mail")}

if __name__ == "__main__":
    for name, draw in art.items():
        for mode in ("light", "dark"): (ROOT.parent/"assets"/f"{name}-{mode}.svg").write_text(draw(mode == "dark"), encoding="utf-8", newline="\n")
    print(f"{len(art)*2} pictures written to assets/")
