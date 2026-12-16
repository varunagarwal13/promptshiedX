"""Static HTML source intervals compared to a script-disabled, offline Chromium layout."""
from __future__ import annotations

import html
import os
import re
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

from lxml import html as lxml_html
from playwright.sync_api import sync_playwright

from .artifacts import sha
from .ir import Builder
from .screen import norm

SKIP = {"script", "style", "template", "noscript", "head", "title", "svg"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}
ATTR = re.compile(r"""\s(alt|title|aria-label|aria-description|content)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
STYLES = ["display", "visibility", "opacity", "color", "background-color",
          "font-size", "clip-path", "overflow", "z-index"]


class SourceTokens(HTMLParser):
    def __init__(self, source: str):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [m.end() for m in re.finditer("\n", source)]
        self.stack = []
        self.found = []
        self.ordinal = 0
        self.exclusions = set()
        self.repairs = False

    def raw_position(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        self.ordinal += 1
        if self.ordinal > 50000 or len(self.stack) > 500:
            raise ValueError("HTML quota")
        attrs = dict(attrs)
        if tag in {"iframe", "object", "embed", "frame", "base"}:
            self.exclusions.add("external_context")
        if tag == "meta" and str(attrs.get("http-equiv", "")).casefold() == "refresh":
            self.exclusions.add("navigation")
        if tag == "link" and "stylesheet" in (attrs.get("rel") or "").casefold():
            self.exclusions.add("unresolved_stylesheet")
        if tag not in VOID:
            self.stack.append((tag, self.ordinal))
        offset = self.raw_position()
        for m in ATTR.finditer(self.get_starttag_text()):
            name = m.group(1).lower()
            if name == "content" and tag != "meta":
                continue
            group = next(k for k in (2, 3, 4) if m.group(k) is not None)
            a, b = m.span(group)
            self._append(offset + a, offset + b, "attribute", name)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        elif tag not in VOID:
            self.repairs = True
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    break

    def _append(self, a, b, kind, name=None):
        if a >= b:
            return
        path = tuple(self.stack)
        if kind == "text" and self.found and self.found[-1][1:] == [a, kind, name, path]:
            self.found[-1][1] = b
        else:
            self.found.append([a, b, kind, name, path])

    def handle_data(self, data):
        if self.stack and self.stack[-1][0] == "style" and re.search(r"@import|url\s*\(", data, re.I):
            self.exclusions.add("unresolved_css_resource")
        if any(t in SKIP for t, _ in self.stack):
            return
        a = self.raw_position()
        self._append(a, a + len(data), "text")

    def handle_entityref(self, name):
        self.handle_data("&" + name + (";" if self.source.startswith("&" + name + ";", self.raw_position()) else ""))

    def handle_charref(self, name):
        self.handle_entityref("#" + name)

    def handle_comment(self, data):
        a = self.raw_position() + 4
        if self.source[a:a + len(data)] == data:
            self._append(a, a + len(data), "comment")


class StaticBrowser:
    """Private ephemeral profile. No extensions, script execution or external resources."""
    def __init__(self, executable=None):
        self.executable = executable or os.environ.get("PSX_CHROMIUM")
        self.owner = self.browser = self.context = self.page = None

    def __enter__(self):
        self.owner = sync_playwright().start()
        try:
            if not self.executable:
                for path in ("C:/Program Files/Google/Chrome/Application/chrome.exe",
                             "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"):
                    if Path(path).is_file():
                        self.executable = path
                        break
            self.browser = self.owner.chromium.launch(executable_path=self.executable, headless=True,
                                                       chromium_sandbox=True)
            self.context = self.browser.new_context(
                java_script_enabled=False, offline=True, service_workers="block",
                viewport={"width": 1366, "height": 768}, device_scale_factor=1,
                reduced_motion="reduce", locale="en-US")
            self.page = self.context.new_page()
            self.page.route("**/*", lambda route: route.abort())
            self.session = self.context.new_cdp_session(self.page)
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *args):
        if self.browser:
            self.browser.close()
        if self.owner:
            self.owner.stop()

    def snapshot(self, text):
        self.page.set_content(text, wait_until="domcontentloaded", timeout=5000)
        data = self.session.send("DOMSnapshot.captureSnapshot", {
            "computedStyles": STYLES, "includePaintOrder": True})
        if len(data["documents"]) != 1:
            raise ValueError("Unexpected subdocument")
        doc, strings = data["documents"][0], data["strings"]
        nodes, layout = doc["nodes"], doc["layout"]
        if len(nodes["nodeType"]) > 50000:
            raise ValueError("DOM node limit")
        box = {j: i for i, j in enumerate(layout["nodeIndex"])}
        mapping, shown = defaultdict(list), []
        for i, ty in enumerate(nodes["nodeType"]):
            if ty != 3 or nodes["nodeValue"][i] < 0:
                continue
            value = strings[nodes["nodeValue"][i]]
            if not value.strip():
                continue
            lineage, flags, node = [], set(), i
            while node >= 0:
                lineage.append(node)
                index = box.get(node)
                if index is not None:
                    attrs = {k: strings[v] for k, v in zip(STYLES, layout["styles"][index], strict=False) if v >= 0}
                    if attrs.get("visibility") in {"hidden", "collapse"} or attrs.get("display") == "none":
                        flags.add("css_hidden")
                    if float(attrs.get("opacity", "1")) < .05:
                        flags.add("transparent")
                    if attrs.get("clip-path", "none") != "none":
                        flags.add("clip_path")
                    if attrs.get("color") and attrs.get("color") == attrs.get("background-color"):
                        flags.add("low_contrast")
                    if attrs.get("font-size", "").endswith("px") and float(attrs["font-size"][:-2]) < 3:
                        flags.add("microfont")
                av = nodes["attributes"][node]
                attr = {strings[k]: strings[v] for k, v in zip(av[::2], av[1::2], strict=True)}
                if attr.get("aria-hidden", "").lower() == "true":
                    flags.add("aria_hidden")
                node = nodes["parentIndex"][node]
            bounds = paint = None
            if i not in box:
                flags.add("no_layout")
            else:
                rank = box[i]
                bounds, paint = layout["bounds"][rank], layout["paintOrders"][rank]
                x, y, w, h = bounds
                if x + w <= 0 or y + h <= 0 or x >= 1366:
                    flags.add("off_canvas")
                if w * h <= 0:
                    flags.add("empty_layout")
            visible = not (flags - {"aria_hidden", "low_contrast", "clip_path", "microfont"})
            if visible:
                shown.append(value)
            mapping[norm(value)].append((value, {"node": i, "node_path": lineage[::-1],
                                        "box_css": bounds, "paint_order": paint}, flags, visible))
        return mapping, "\n".join(shown), len(nodes["nodeType"])


def parse_html(raw: bytes, renderer: StaticBrowser, *, include_aux=False):
    b = Builder("H", raw)
    text = raw.decode("utf-8", errors="strict")
    lexer = SourceTokens(text)
    lexer.feed(text)
    lexer.close()
    if lexer.exclusions:
        raise ValueError(",".join(sorted(lexer.exclusions)))
    independent = lxml_html.fromstring(text, parser=lxml_html.HTMLParser(no_network=True))
    independent_text = independent.text_content()
    plain = norm(independent_text)
    mapping, shown, node_count = renderer.snapshot(text)
    prior = offset = 0
    mismatches = 0
    for a, end, kind, name, path in sorted(lexer.found):
        source_part = text[a:end]
        decoded = html.unescape(source_part) if kind != "comment" else source_part
        if not decoded.strip():
            continue
        offset += len(text[prior:a].encode())
        raw_end = offset + len(source_part.encode())
        prior = end
        flags = set()
        native = {"type": "html_" + kind, "raw": [offset, raw_end], "tag_path": path,
                  "attribute": name, "raw_sha256": sha(source_part)}
        offset = raw_end
        exposed = kind == "text"
        aligned, visibility = False, "auxiliary"
        if exposed:
            options = mapping.get(norm(decoded), ())
            if len(options) == 1:
                observed, loc, features, visible = options[0]
                native.update(loc)
                flags.update(features)
                aligned = decoded == observed and not lexer.repairs
                visibility = "visible" if visible else "hidden"
            else:
                flags.add("ambiguous_dom" if options else "missing_dom")
                visibility = "uncertain"
            if norm(decoded) not in plain:
                flags.add("secondary_missing")
                aligned = False
            if not aligned:
                mismatches += 1
        else:
            flags.add(kind)
            if name:
                flags.add(name)
        if source_part != decoded:
            flags.add("entity_expansion")
        b.add(decoded, native, visibility=visibility, reasons=flags,
              reversible=aligned and exposed, consume=exposed or include_aux)
    b.views = {"engine": renderer.browser.version, "parser": "html.parser+lxml+DOMSnapshot",
               "dom_nodes": node_count, "layout_sha256": sha(shown),
               "lxml_sha256": sha(independent_text), "source_sha256": sha(text),
               "unmatched": mismatches, "tree_repair": lexer.repairs or bool(lexer.stack),
               "auxiliary_consumed": include_aux}
    if lexer.stack or lexer.repairs:
        b.failures.append("unresolved_html_repair")
    return b.finish()
