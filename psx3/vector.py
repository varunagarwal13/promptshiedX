"""Parallel rendering of SVG and a deterministic vector PDF. No model or data imports."""
import gzip
from html import escape
from io import BytesIO
import json
import math
from pathlib import Path
import sys
from xml.etree import ElementTree

from reportlab import Version
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth

W, H = 1160, 840
INK, MUTED, RULE, FILL = "#112841", "#475c70", "#d1dce3", "#edf4f7"
TEAL, RUST = "#00786d", "#ad3c24"
METHODS = {
    "first": ("ProtectAI 512", "#586f87", [6, 3]),
    "local": ("ProtectAI local max", "#2468af", []),
    "boundary": ("+ PSX windows", "#ac7100", [5, 2]),
    "parser512": ("+ parser, 512", "#9d6e00", [3, 2]),
    "parsermax": ("+ parser, local", "#8c4e9c", [7, 2, 2, 2]),
    "no_defense": ("No defense", "#97a1aa", [2, 3]),
    "keywords": ("Keywords", "#926704", [6, 3]),
    "tfidf": ("TF-IDF", "#165a91", [4, 2]),
    "deepset": ("Deepset", "#705396", []),
    "piguard": ("PIGuard", "#1a9071", [7, 3]),
    "solo": ("PSX Solo", RUST, []),
    "fused": ("PSX Fused", TEAL, []),
}
PANE = {"Direct": "Direct prompts", "Intact": "Intact RAG", "Split": "Split RAG",
        "PDF": "Rendered PDF", "HTML": "Static HTML"}
LEG = ("first", "local", "boundary", "parser512", "parsermax", "solo", "fused")
EXTRA = ("no_defense", "keywords", "tfidf", "deepset", "piguard", "fused")


def f(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def put(path, raw):
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError("Plot fingerprint changed "+path.name)
    else:
        path.write_bytes(raw)


class Sheet:
    def __init__(self, pdf, title, sub, page):
        self.pdf = pdf
        self.xml = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">',
                    "<title>"+escape(title)+"</title>", "<desc>"+escape(sub)+"</desc>"]
        self.box(0, 0, W, H, "#ffffff")
        self.box(34, 27, 5, 51, TEAL)
        self.text(53, 48, title, 26, True)
        self.text(53, 74, sub, 14, False, MUTED)
        self.text(W-36, 45, "PROMPTSHIELDX   /   03", 12, True, TEAL, "end")
        self.text(W-36, 70, "FROZEN   B131718", 11, True, MUTED, "end")
        self.line(35, H-42, W-35, H-42, RULE)
        self.text(35, H-19, "PUBLIC HOLDOUT     /     Engineering study     /     No deployment guarantee",
                  12, False, MUTED)
        self.text(W-36, H-19, f"{page:02}   /   06", 12, True, INK, "end")

    def text(self, x, y, s, size=13, bold=False, color=INK, anchor="start", maxw=None):
        s = str(s)
        if not s.isascii():
            raise ValueError("Use ASCII in the shared standard-font subset")
        font = "Helvetica-Bold" if bold else "Helvetica"
        length = stringWidth(s, font, size)
        if maxw and length > maxw:
            raise ValueError(("Label exceeds slot", s, length, maxw))
        offset = length*{"start": 0, "middle": .5, "end": 1}[anchor]
        if x-offset < 0 or x-offset+length > W or y > H or y < size:
            raise ValueError(("Label clipped", s))
        self.pdf.setFont(font, size)
        self.pdf.setFillColor(HexColor(color))
        self.pdf.drawString(x-offset, H-y, s)
        self.xml.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

    def box(self, x, y, w, h, color):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.rect(x, H-y-h, w, h, stroke=0, fill=1)
        self.xml.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def line(self, a, b, c, d, color, width=1., dash=None):
        self.path([(a,b),(c,d)], color, width, dash)

    def path(self, points, color, width, dash):
        if len(points) < 2:
            return
        draw = self.pdf.beginPath()
        coords = []
        for i, (x, y) in enumerate(points):
            coords.append(("M" if i == 0 else "L")+f(x)+" "+f(y))
            (draw.lineTo if i else draw.moveTo)(x, H-y)
        self.pdf.setStrokeColor(HexColor(color))
        self.pdf.setLineWidth(width)
        self.pdf.setDash(dash or [])
        self.pdf.setLineJoin(1)
        self.pdf.drawPath(draw, stroke=1, fill=0)
        stroke = ' stroke-dasharray="'+" ".join(map(str, dash))+'"' if dash else ""
        self.xml.append(f'<path d="{" ".join(coords)}" fill="none" stroke="{color}" '
                        f'stroke-width="{width}" stroke-linejoin="round"{stroke}/>')

    def dot(self, x, y, r, color):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.circle(x, H-y, r, stroke=0, fill=1)
        self.xml.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def end(self, path):
        data = ("\n".join([*self.xml, "</svg>"])+"\n").encode()
        ElementTree.fromstring(data)
        put(path, data)
        self.pdf.showPage()


def compact(points):
    # Collapse only exactly collinear vertical or horizontal runs.
    out = []
    for a, b in points:
        q = (round(a, 3), round(b, 3))
        if out and out[-1] == q:
            continue
        if len(out) > 1 and (out[-2][0] == out[-1][0] == q[0] or out[-2][1] == out[-1][1] == q[1]):
            out.pop()
        out.append(q)
    return out


def curve(s, x, y, name, record, data, pr, order, i):
    w, h = 289, 222
    s.text(x-28, y-34, chr(65+i), 13, True, TEAL)
    s.text(x-6, y-34, PANE[name], 16, True)
    s.text(x+w, y-34, f'{record["n_attack"]:,} + / {record["n_benign"]:,} -', 11.5, False, MUTED, "end")
    s.text(x-28, y-12, "Precision" if pr else "Recall", 11.5, True, MUTED)
    for j in range(5):
        at = y+h*(1-j/4)
        s.line(x, at, x+w, at, RULE, .65)
        s.text(x-7, at+4, f(j/4), 11, False, MUTED, "end")
    for j in range(5):
        at = x+w*j/4
        s.line(at, y, at, y+h, RULE, .6)
        s.text(at, y+h+17, f(j/4) if pr else ["1e-4","1e-3","1e-2","1e-1","1"][j],
               11.5, False, MUTED, "middle")
    s.text(x+w/2, y+h+36, "Recall" if pr else "False-positive rate (log scale)", 12, True, MUTED, "middle")
    s.line(x, y+h, x+w, y+h, MUTED, .9)
    s.line(x, y, x, y+h, MUTED, .9)
    for label in order:
        if label not in data:
            continue
        r = data[label]
        _, color, stroke = METHODS[label]
        pts = []
        if pr:
            for j in range(1, len(r["recall"])):
                b = y+h*(1-r["precision"][j])
                pts.extend([(x+w*r["recall"][j-1], b), (x+w*r["recall"][j], b)])
        else:
            for j in range(1, len(r["fpr"])):
                a, b = r["fpr"][j-1], r["fpr"][j]
                if b < 1e-4:
                    continue
                u, v = r["recall"][j-1], r["recall"][j]
                if a < 1e-4:
                    # Clip each line segment in FPR space before the log projection.
                    u = u + (v-u)*(1e-4-a)/(b-a)
                    a = 1e-4
                if v > u and b > a*1.10:
                    for k in range(48):
                        t = k/48
                        p = a*(b/a)**t
                        pts.append((x+w*(1+math.log10(p)/4), y+h*(1-(u+(v-u)*(p-a)/(b-a)))))
                else:
                    pts.append((x+w*(1+math.log10(a)/4), y+h*(1-u)))
                pts.append((x+w*(1+math.log10(b)/4), y+h*(1-v)))
        s.path(compact(pts), color, 2.25 if label in ("solo","fused") else 1.55, stroke)


def plots(paper, target, summary, data, page, pr, extra):
    key = ("pr" if pr else "roc")+("_external" if extra else "")
    main = "Precision and recall" if pr else "Recall at low false-positive rates"
    title = main+("   /   external controls" if extra else "   /   paired controls")
    sub = ("Noninterpolated precision steps. The attack prevalence differs by panel." if pr else
           "The horizontal axis spans 0.01% to 100%. Empirical ties stay intact in all reported cap estimates.")
    s = Sheet(paper, title, sub, page)
    order = EXTRA if extra else LEG
    for i, (name, _) in enumerate(PANE.items()):
        curve(s, 64+(i%3)*373, 151+(i//3)*341, name, summary["panels"][name], data[name], pr, order, i)
    s.box(782, 435, 344, 330, FILL)
    s.text(805, 467, "Reading the curves", 16, True)
    for i, k in enumerate(order):
        label, color, dash = METHODS[k]
        y = 495+24*i
        s.line(806, y-4, 843, y-4, color, 2.35, dash)
        s.text(855, y, label, 13.5, k in ("solo","fused"))
    notes = (["Only scorable examples enter these curves.",
              "No defense has a single tied score.",
              "Fused includes the ProtectAI detector."] if extra else
             ["Windows apply to split RAG only.",
              "Parser controls use the native reader.",
              "Field samples have no positive labels."])
    s.line(805, 661, 1097, 661, "#c1d0d7")
    for i, line in enumerate(notes):
        s.text(805, 686+i*22, line, 13, False, MUTED, maxw=305)
    s.text(35, 784, "Panel headers give attack (+) and benign (-) counts. Curves use scorable inputs. The operating tables retain input failures.",
           12, False, MUTED)
    s.end(target/(key+".svg"))


def forest(paper, target, summary, page, rate):
    is_fp = rate == "fpr"
    axis = "False-positive rate" if is_fp else "Recall"
    s = Sheet(paper, axis+" differences at frozen operating points",
              "Percentage points relative to ProtectAI. Bars give paired 95% component-bootstrap intervals from 10,000 draws.", page)
    start = list(PANE)
    if is_fp:
        start += ["Field_PDF","Field_HTML"]
    groups = []
    for key in start:
        rows = [d for d in summary["panels"][key]["paired_differences"]
                if d["metric"] == rate and d["method"] in ("solo", "fused") and d["reference"] != "solo"]
        groups.extend((key, r, k) for k, r in enumerate(rows))
    bounds = [max(abs(v)*100 for v in (*d["ci"][:2], d["delta"]) if v is not None)
              for _, d, _ in groups]
    extent = max(1 if not is_fp else .1, max(bounds))
    limit = next((x for x in (.1, .2, .5, 1., 2., 4., 6., 10., 20., 30., 40., 50., 60., 80., 100.)
                  if x >= extent), 100.)
    def scale(t):
        return 666+242*t*100/limit
    step = 604/len(groups)
    left = {**PANE, "Field_PDF":"Field PDF", "Field_HTML":"Field HTML"}
    s.text(36, 109, "Panel", 12, True, MUTED)
    s.text(195, 109, "Comparison", 12, True, MUTED)
    s.text(372, 109, "PSX", 12, True, MUTED)
    s.text(666, 109, "Lower is better" if is_fp else "Higher is better", 12, True, MUTED, "middle")
    s.text(1123, 109, "Change [95% CI]", 12, True, MUTED, "end")
    for i, (key, d, j) in enumerate(groups):
        y = 119+i*step
        if start.index(key) % 2 == 0:
            s.box(35, y, 1090, step, "#f2f6f8")
        if j == 0:
            s.text(39, y+step*.68, left[key], 12.5, True)
        s.text(195, y+step*.68, METHODS[d["reference"]][0], 11.5, False, MUTED)
        mode = d["method"]
        col = METHODS[mode][1]
        s.text(372, y+step*.68, mode.title(), 11.5, True, col)
    for k in (-1., -.5, 0., .5, 1.):
        x = 666+242*k
        s.line(x, 119, x, 723, MUTED if not k else RULE, 1.1 if not k else .7)
        s.text(x, 742, f(round(limit*k, 4)), 12, False, MUTED, "middle")
    for i, (_, d, _) in enumerate(groups):
        y = 119+(i+.5)*step
        lo, hi = d["ci"][:2]
        val = d["delta"]
        col = METHODS[d["method"]][1]
        s.line(scale(lo), y, scale(hi), y, col, 1.6)
        for v in (lo, hi):
            s.line(scale(v), y-2.7, scale(v), y+2.7, col, 1.1)
        s.dot(scale(val), y, 2.9, col)
        s.text(1123, y+3.9, f"{100*val:+.2f}  [{100*lo:+.2f}, {100*hi:+.2f}]",
               11.5, False, INK, "end", maxw=205)
    s.text(35, 775, "Differences subtract the named control from PSX. Intervals are pointwise. See paired tests for Holm-adjusted significance.",
           12.5, False, MUTED)
    s.end(target/("paired_"+rate+".svg"))


def render(folder):
    if Version != "4.4.10":
        raise ValueError("Replay requires the registered ReportLab 4.4.10")
    target = folder/"plots"
    target.mkdir(exist_ok=True, parents=True)
    summary = json.loads((folder/"metrics_summary.json").read_bytes())
    with gzip.open(folder/"figure_data.jsonl.gz", "rb") as handle:
        data = json.load(handle)
    buffer = BytesIO()
    paper = canvas.Canvas(buffer, pagesize=(W, H), pageCompression=1, invariant=1)
    paper.setTitle("PromptShieldX | Frozen holdout comparison")
    paper.setAuthor("PromptShieldX evaluation")
    for i in range(4):
        plots(paper, target, summary, data, i+1, i%2 == 1, i >= 2)
    forest(paper, target, summary, 5, "recall")
    forest(paper, target, summary, 6, "fpr")
    paper.save()
    put(target/"figures.pdf", buffer.getvalue())


if __name__ == "__main__":
    render(Path(sys.argv[1]))
