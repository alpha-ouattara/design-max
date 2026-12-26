#!/usr/bin/env python3
"""Add slide transitions (fade, push, morph) to a .pptx. Zero dependencies.

Usage: python add_pptx_transitions.py in.pptx -o out.pptx --default fade --morph 3,4 --push 6
Slide numbers are presentation order and name the ARRIVING slide.
"""
import argparse
import posixpath
import re
import sys
import zipfile

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159 = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"

FADE = f'<p:transition xmlns:p="{P}" spd="med"><p:fade/></p:transition>'
PUSH = f'<p:transition xmlns:p="{P}" spd="med"><p:push dir="l"/></p:transition>'
MORPH = (
    f'<mc:AlternateContent xmlns:mc="{MC}">'
    f'<mc:Choice xmlns:p159="{P159}" Requires="p159">'
    f'<p:transition xmlns:p="{P}" xmlns:p14="{P14}" spd="slow" p14:dur="900">'
    '<p159:morph option="byObject"/></p:transition></mc:Choice>'
    f"<mc:Fallback>{FADE}</mc:Fallback></mc:AlternateContent>"
)
XML = {"fade": FADE, "push": PUSH, "morph": MORPH}
EXISTING = re.compile(
    r"<mc:AlternateContent\b(?:(?!</mc:AlternateContent>).)*?<p:transition\b.*?</mc:AlternateContent>"
    r"|<p:transition\b[^>]*/>|<p:transition\b.*?</p:transition>",
    re.S,
)


def slide_order(z):
    """Slide part names in presentation order (file numbers may differ)."""
    rels = z.read("ppt/_rels/presentation.xml.rels").decode("utf-8")
    targets = {}
    for tag in re.findall(r"<Relationship\b[^>]*>", rels):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', tag))
        t = attrs.get("Target", "")
        targets[attrs.get("Id")] = t.lstrip("/") if t.startswith("/") else posixpath.join("ppt", t)
    pres = z.read("ppt/presentation.xml").decode("utf-8")
    return [targets[r] for r in re.findall(r'<p:sldId\b[^>]*?r:id="([^"]+)"', pres)]


def apply(xml, kind):
    xml = EXISTING.sub("", xml)
    # Schema order: cSld, clrMapOvr, transition, timing, extLst (of the slide root).
    m = re.search(r"<p:timing\b", xml)
    if not m:
        m = re.search(r"<p:extLst\b(?:(?!</p:extLst>).)*</p:extLst>\s*</p:sld>", xml, re.S)
        # The greedy guard above must not match an extLst nested inside cSld.
        if m and "</p:cSld>" in xml[m.start():]:
            m = None
    pos = m.start() if m else xml.rindex("</p:sld>")
    return xml[:pos] + XML[kind] + xml[pos:]


def numbers(text):
    return {int(n) for n in text.split(",") if n.strip()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--default", choices=["fade", "push", "none"], default="fade")
    ap.add_argument("--morph", type=numbers, default=set())
    ap.add_argument("--push", type=numbers, default=set())
    a = ap.parse_args()

    with zipfile.ZipFile(a.source) as z:
        slides = slide_order(z)
        bad = (a.morph | a.push) - set(range(1, len(slides) + 1))
        if bad:
            sys.exit(f"Unknown slide number(s): {sorted(bad)} (deck has {len(slides)})")
        plan = {}
        for i, name in enumerate(slides, 1):
            kind = "morph" if i in a.morph else "push" if i in a.push else a.default
            if kind != "none":
                plan[name] = kind
        parts = [(info, z.read(info.filename)) for info in z.infolist()]

    with zipfile.ZipFile(a.output, "w", zipfile.ZIP_DEFLATED) as out:
        for info, data in parts:
            if info.filename in plan:
                data = apply(data.decode("utf-8"), plan[info.filename]).encode("utf-8")
            out.writestr(info, data)
    print(f"{len(plan)}/{len(slides)} transitions written to {a.output}")


if __name__ == "__main__":
    main()
