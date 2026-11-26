#!/usr/bin/env python3
"""Convert local PDF files to intermediate.md + PNG figures + TXT tables.

V2 stage 1: sequential reusable models, bounded native-page cache, transactional
document-level resume, resource cleanup and performance reporting. All original
content extraction/post-processing rules and image/model settings are retained.

The sole document input is a PDF. No HTML, arXiv, DOI lookup, remote document
service or GPT API is used. Docling's local layout/table/formula models download
on first use. Formula transcription is model inference, not exact recovery of
the author's LaTeX. See quality_report.json and README_TR.md.
"""
from __future__ import annotations

import argparse
import gc
import csv
import hashlib
import importlib.metadata
import itertools
import io
import json
import logging
import math
import os
import platform
import re
import sys
import threading
import time
import unicodedata
from collections import Counter, OrderedDict
from difflib import SequenceMatcher
from pathlib import Path

import fitz


VERSION = "2.0.0-stage1"
BIB = re.compile(r"(?<![A-Za-z0-9_\\])\[(\d+(?:\s*[,;–—-]\s*\d+)*)\]")
URL = re.compile(r"https?://[^\s<>]+", re.I)
MATH = re.compile(r"\$\$.*?\$\$|(?<!\\)\$(?:\\.|[^$])*?(?<!\\)\$", re.S)
ACK = re.compile(r"^(?:(?:[IVXLCDM]+|\d+)[.\s]+)?acknowledg(?:e)?ments?\s*[:.]?$", re.I)
REF = re.compile(r"^(?:(?:[IVXLCDM]+|\d+)[.\s]+)?(?:references|bibliography)\s*[:.]?$", re.I)
DEDICATION = re.compile(r"^(?:(?:[IVXLCDM]+|\d+)[.\s]+)?dedication\s*[:.]?$", re.I)


def flat(text):
    return re.sub(r"\s+", " ", str(text).replace("\u00a0", " ")).strip()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def strip_citations(text, reference_numbers=None, counter=None):
    """Strip bibliographic numeric brackets, protecting LaTeX and obvious indices.

    Bare numeric brackets are inherently ambiguous in PDF text. Known reference
    numbers plus context reduce mistakes, but the report still requires review.
    """
    counter = counter if counter is not None else Counter()
    reference_numbers = reference_numbers or set()

    def clean_segment(segment):
        def replace(match):
            values = [int(x) for x in re.findall(r"\d+", match[1])]
            prefix = segment[max(0, match.start() - 45):match.start()]
            # Do not turn numeric intervals or index expressions into citations.
            if re.search(r"(?:range|interval|domain|indices|index|bounds?)\s*(?:of|is|in|:)?\s*$", prefix, re.I):
                return match[0]
            if reference_numbers and not all(v in reference_numbers for v in values):
                return match[0]
            if 0 in values:
                return match[0]
            counter["numeric_citation_groups_removed"] += 1
            return "⟦CITE⟧"
        segment = BIB.sub(replace, segment)
        segment = re.sub(r"\bIn\s*⟦CITE⟧\s*,\s*([a-z])", lambda m: m[1].upper(), segment)
        segment = re.sub(r"\bin\s*⟦CITE⟧\s*,\s*", "", segment)
        segment = re.sub(r"\binspired by\s*⟦CITE⟧", "inspired by prior work", segment)
        segment = re.sub(r"\bproposed by\s*⟦CITE⟧", "previously proposed", segment)
        segment = segment.replace("⟦CITE⟧", "")
        segment = URL.sub("", segment)
        segment = re.sub(r"\s+([,.;:!?])", r"\1", segment)
        segment = re.sub(r",\s*,", ",", segment)
        segment = re.sub(r",\s*([.;:])", r"\1", segment)
        return segment

    parts, last = [], 0
    for match in MATH.finditer(text):
        parts.extend([clean_segment(text[last:match.start()]), match[0]])
        last = match.end()
    parts.append(clean_segment(text[last:]))
    return flat("".join(parts))


def bbox_top_left(prov, pdf):
    box = prov.bbox
    coords = [float(box.l), float(box.t), float(box.r), float(box.b)]
    if str(box.coord_origin).lower().endswith("bottomleft"):
        height = pdf[prov.page_no - 1].rect.height
        coords = [box.l, height-box.t, box.r, height-box.b]
    return list(fitz.Rect(coords).normalize())


def location(item, pdf):
    return [{"page": p.page_no, "bbox": bbox_top_left(p, pdf)} for p in item.prov]


def reference_ids(pdf):
    started = False
    numbers = set()
    for page in pdf:
        # Use physical columns separately, avoiding right/left line interleaving.
        for side in [fitz.Rect(0, 0, page.rect.width/2, page.rect.height),
                     fitz.Rect(page.rect.width/2, 0, page.rect.width, page.rect.height)]:
            lines = page.get_text(clip=side, sort=True).splitlines()
            for line in lines:
                if REF.fullmatch(flat(line)):
                    started = True
                if started:
                    m = re.match(r"\s*\[(\d+)\]", line)
                    if m:
                        numbers.add(int(m[1]))
    return numbers


def bibliography_cutoff(pdf):
    """Find reference heading in PDF; used to discard reference items reliably."""
    for pno, page in enumerate(pdf, 1):
        for block in page.get_text("blocks"):
            if REF.fullmatch(flat(block[4])):
                return {"page": pno, "bbox": list(block[:4])}
    return None


def latex_body(text):
    text = text.strip()
    for left, right in [("$$", "$$"), (r"\[", r"\]"), ("$", "$")]:
        if text.startswith(left) and text.endswith(right):
            text = text[len(left):-len(right)].strip()
            break
    text = re.sub(r"</?formula>", "", text).strip()
    return text


def canonical_native(text):
    text = re.sub(r"\(\d+\)\s*$", "", text)
    text = unicodedata.normalize("NFKC", text).replace("∗", "*")
    text = re.sub(r"∥+", "∥", text)
    return "".join(c for c in text if not c.isspace() and c not in "_^{},ˆ˜"
                   and not (0xE000 <= ord(c) <= 0xF8FF) and not unicodedata.combining(c))


def canonical_latex(tex):
    """Map semantic leaves back to their exact LaTeX character spans."""
    from pylatexenc.latex2text import LatexNodes2Text
    renderer = LatexNodes2Text()
    ignored = {"frac", "dfrac", "tfrac", "text", "mathrm", "mathit", "mathbf", "mathcal", "operatorname",
               "left", "right", "quad", "qquad", "displaystyle", "textstyle", "hat", "widehat", "tilde", "widetilde",
               "bar", "overline", "limits", "nolimits", "!", ",", ";", ":", " ", "\\"}
    tokens = []
    i = 0
    while i < len(tex):
        env = re.match(r"\\(?:begin|end)\s*\{[^}]+\}", tex[i:])
        if env:
            i += len(env[0]); continue
        match = re.match(r"\\([A-Za-z]+|.)", tex[i:], re.S)
        if match:
            raw, command = match[0], match[1]
            end = i + len(raw)
            if command in ignored:
                i = end; continue
            value = {"sqrt": "√", "|": "∥", "colon": ":", "ldots": "...", "dots": "...",
                     "cdots": "...", "lVert": "∥", "rVert": "∥"}.get(command)
            if value is None:
                value = renderer.latex_to_text(raw)
        else:
            raw, end = tex[i], i+1
            value = raw
            if raw == "&":  # alignment separator, unlike escaped \&
                i = end; continue
        for char in canonical_native(value):
            tokens.append((char, i, end))
        i = end
    return "".join(t[0] for t in tokens), tokens


def reconcile_formula(tex, original, item, pdf):
    """Conservatively reconcile a few OCR leaf errors with native PDF glyphs.

    Never builds a formula from an external source. Only high-agreement strings
    allow small local edits; raw model output and all edits are retained in manifest.
    Scanned PDFs without trustworthy native text bypass this step.
    """
    corrections = []
    number = re.search(r"\((\d+)\)\s*$", original)
    if number:
        digits = r"\s*".join(number[1])
        label = r"\(\s*" + digits + r"\s*\)"
        tex = re.sub(r"\\text\s*\{\s*" + label + r"\s*\}", "", tex)
        tex = re.sub(r"(?:\\quad\s*|\\\s*)?" + label + r"\s*$", "", tex).strip()
    # Style can be checked unambiguously for Computer Modern italic fonts.
    plain_letters, calligraphic_letters = set(), set()
    for prov in item.prov:
        rect = fitz.Rect(bbox_top_left(prov, pdf))
        for block in pdf[prov.page_no-1].get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if rect.intersects(fitz.Rect(span["bbox"])):
                        if "CMMI" in span["font"].upper():
                            plain_letters.update(span["text"])
                        if "CMSY" in span["font"].upper():
                            calligraphic_letters.update(span["text"])
    def plain_style(m):
        char = m[1]
        if char in plain_letters and char not in calligraphic_letters:
            corrections.append({"before": m[0], "after": char, "reason": "native Computer Modern italic glyph"})
            return char
        return m[0]
    tex = re.sub(r"\\mathcal\s*\{\s*([A-Za-z])\s*\}", plain_style, tex)
    actual, tokens = canonical_latex(tex)
    native = canonical_native(original)
    matcher = SequenceMatcher(None, actual, native, autojunk=False)
    edits = []
    operations = [op for op in matcher.get_opcodes() if op[0] != "equal"]
    changed_chars = sum(max(b-a, d-c) for _, a,b,c,d in operations)
    if matcher.ratio() >= 0.90 and changed_chars <= 6:
        styles = {m[1]: m[0] for m in re.finditer(r"\\mathcal\s*\{\s*([A-Za-z])\s*\}", tex)}
        for kind, a,b,c,d in operations:
            replacement = native[c:d]
            before = actual[a:b]
            # Flat PDF extraction may swap super/subscript order. Never move or
            # delete operators, stars, digits, or layout delimiters to match it.
            if kind == "delete":
                continue
            if kind == "insert" and not re.fullmatch(r"[A-Za-z]{1,2}", replacement):
                continue
            if kind == "replace" and not (
                (before.isalpha() and replacement.isalpha())
                or (before in {"|", "[", "]"} and replacement in {"|", "[", "]"})
            ):
                continue
            if max(b-a, d-c) > 4 or any(ch in "{}" for ch in replacement):
                continue
            if a == b:
                start = tokens[a][1] if a < len(tokens) else len(tex)
                end = start
            else:
                start, end = tokens[a][1], tokens[b-1][2]
                # Do not rewrite only part of a multi-letter LaTeX command.
                if (a and tokens[a-1][1] == start) or (b < len(tokens) and tokens[b][2] == end):
                    continue
            if len(replacement) == 1 and replacement in styles:
                replacement = styles[replacement]
            elif len(replacement) > 1 and replacement.isalpha() and tex[start:end].startswith("\\"):
                replacement = r"\mathrm{" + replacement + "}"
            elif replacement == "∥":
                replacement = r"\|"
            elif replacement and not re.fullmatch(r"[A-Za-z0-9\[\]()|+*=:<>.\-]+", replacement):
                continue
            edits.append((start,end,replacement))
        for start,end,replacement in sorted(edits, reverse=True):
            corrections.append({"before": tex[start:end], "after": replacement, "reason": "high-agreement native PDF glyph reconciliation"})
            tex = tex[:start]+replacement+tex[end:]
    # Native leading all-capital metric names are authoritative when present.
    metric = re.match(r"^\s*([A-Z]{2,})\s*=", original)
    if metric and "=" in tex:
        prefix, rest = tex.split("=",1)
        if canonical_latex(prefix)[0].lower() == metric[1].lower():
            tex = r"\mathrm{" + metric[1] + "}=" + rest
    for name in set(re.findall(r"\b([A-Za-z]{3,})\s*[({]", original)):
        pattern = r"(?<![A-Za-z\\])" + r"\s*".join(map(re.escape, name)) + r"(?=\s*(?:\\left\s*)?(?:\\)?[({])"
        tex = re.sub(pattern, lambda _: r"\operatorname{"+name+"}", tex)
    if number:
        tex += r" \tag{" + number[1] + "}"
    return tex, corrections, round(matcher.ratio(), 4)


GREEK = dict(zip("αβγδϵεζηθιϰκλμνξπρστυφχψωΓΔΘΛΞΠΣΥΦΨΩ",
                ["alpha","beta","gamma","delta","epsilon","varepsilon","zeta","eta","theta","iota",
                 "varkappa","kappa","lambda","mu","nu","xi","pi","rho","sigma","tau","upsilon",
                 "phi","chi","psi","omega","Gamma","Delta","Theta","Lambda","Xi","Pi","Sigma","Upsilon","Phi","Psi","Omega"]))


def span_latex(text, font):
    output = []
    for c in text.strip():
        if c in GREEK:
            output.append("\\"+GREEK[c]+" ")
        elif c in "−×⊗·∈∑∞≤≥∗⊕":
            output.append({"−":"-", "×":r"\times ", "⊗":r"\otimes ", "·":r"\cdot ", "∈":r"\in ",
                           "∑":r"\sum ", "∞":r"\infty ", "≤":r"\le ", "≥":r"\ge ", "∗":"*", "⊕":r"\oplus "}[c])
        elif c in "&%#":
            output.append("\\"+c)
        elif "CMSY" in font.upper() and c.isascii() and c.isupper():
            output.append(r"\mathcal{"+c+"}")
        else:
            output.append(c)
    return "".join(output).strip()


def inline_math_from_pdf(item, pdf, text):
    """Recover explicit native math-font runs, including nearby super/subscripts.

    No inference is made for ordinary-font mathematics or scanned prose.
    Spatial components include script spans placed on separate PDF text lines.
    """
    accent_plain=lambda s:s.replace("˜","~").replace("ˆ","^")
    text = unicodedata.normalize("NFKC", accent_plain(text))
    candidates = []
    for prov in item.prov:
        rect = fitz.Rect(bbox_top_left(prov, pdf))
        all_spans = []
        for block in pdf[prov.page_no-1].get_text("rawdict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    for char in span["chars"]:
                        box = fitz.Rect(char["bbox"])
                        if rect.intersects(box) and (box & rect).get_area() > box.get_area()*.5:
                            all_spans.append({"text":char["c"],"font":span["font"],"size":span["size"],
                                              "origin":char["origin"],"bbox":char["bbox"]})
        if not all_spans:
            continue
        sizes = Counter()
        for span in all_spans:
            sizes[round(span["size"],1)] += len(span["text"])
        body_size = sizes.most_common(1)[0][0]
        pool = []
        for span in all_spans:
            font = span["font"].upper()
            mathematical = any(f in font for f in ("CMMI","CMSY"))
            small_label = span["size"] < body_size*.87 and len(span["text"].strip()) <= 8
            roman_operator = "CMR" in font and re.fullmatch(r"[\s\d+\-−=()\[\]/*:.,&˜ˆ]+",span["text"])
            if mathematical or small_label or roman_operator:
                pool.append((span,mathematical))
        groups = []
        included={id(s) for s,_ in pool}
        blockers=[s for s in all_spans if id(s) not in included and s["text"].strip()]
        def connected(a,b):
            if abs(a["origin"][1]-b["origin"][1]) >= 7:
                return False
            left,right=min(a["bbox"][2],b["bbox"][2]),max(a["bbox"][0],b["bbox"][0])
            if right-left >= 4:
                return False
            y=(a["origin"][1]+b["origin"][1])/2
            return not any(left < (s["bbox"][0]+s["bbox"][2])/2 < right
                           and abs(s["origin"][1]-y)<7 for s in blockers)
        for span, is_math in sorted(pool,key=lambda pair:(pair[0]["bbox"][0],pair[0]["origin"][1])):
            hits = []
            for group in groups:
                if any(connected(span,other[0]) for other in group):
                    hits.append(group)
            if not hits:
                groups.append([(span,is_math)])
            else:
                target=hits[0]; target.append((span,is_math))
                for group in hits[1:]:
                    target.extend(group); groups.remove(group)
        for group in groups:
            spans=[s for s,flag in group]
            if not any(flag and s["size"] >= body_size*.87 for s,flag in group):
                continue
            spans.sort(key=lambda s:(s["bbox"][0],s["origin"][1]))
            raw="".join(s["text"] for s in spans).strip()
            if not raw or any(ord(c)<32 or 0xE000<=ord(c)<=0xF8FF for c in raw):
                continue
            size=max(s["size"] for s in spans)
            bases=[s["origin"][1] for s in spans if s["size"]>=size*.9]
            baseline=sorted(bases)[len(bases)//2]
            runs=[]
            pending_accent=None
            for span in spans:
                if span["text"] in {"˜","ˆ"}:
                    command="tilde" if span["text"]=="˜" else "hat"
                    if runs and runs[-1][0]=="" and re.search(r"[A-Za-z]$",runs[-1][1]):
                        runs[-1][1]=runs[-1][1][:-1]+"\\"+command+"{"+runs[-1][1][-1]+"}"
                    else:
                        pending_accent=command
                    continue
                value=span_latex(span["text"],span["font"])
                if not value:
                    continue
                if pending_accent:
                    value="\\"+pending_accent+"{"+value+"}"
                    pending_accent=None
                delta=span["origin"][1]-baseline
                if span["size"]<size*.87 and abs(delta)>1:
                    mode="_" if delta>0 else "^"
                else:
                    mode=""
                if runs and runs[-1][0]==mode:
                    runs[-1][1]+=value
                else:
                    runs.append([mode,value])
            tex="".join(mode+"{"+value+"}" if mode else value for mode,value in runs)
            candidates.append((raw,tex))
            # Native PDF extraction may list superscripts before subscripts,
            # whereas spatial x-order lists the subscript first. Match both.
            reading_raw="".join(s["text"] for s in sorted(spans,key=lambda s:all_spans.index(s))).strip()
            if reading_raw != raw:
                candidates.append((reading_raw,tex))
    replacements=0
    for raw,tex in sorted(set(candidates),key=lambda pair:len(pair[0]),reverse=True):
        if not tex or "$" in tex:
            continue
        raw=unicodedata.normalize("NFKC",accent_plain(raw))
        pattern=r"(?<![A-Za-z0-9])"+r"\s*".join(map(re.escape,re.sub(r"\s+","",raw)))+r"(?![A-Za-z0-9])"
        parts,last=[],0
        for math in MATH.finditer(text):
            segment,n=re.subn(pattern,lambda _:"$"+tex+"$",text[last:math.start()])
            parts.extend([segment,math[0]]);replacements+=n;last=math.end()
        segment,n=re.subn(pattern,lambda _:"$"+tex+"$",text[last:])
        parts.append(segment);replacements+=n;text="".join(parts)
    return text,replacements


def native_cell_lines(page, bbox):
    """Read native words by their centers; return (y, text) for a table cell."""
    rect = fitz.Rect(bbox.l-0.8, bbox.t-0.8, bbox.r+0.8, bbox.b+0.8)
    words = [w for w in page.get_text("words")
             if rect.contains(fitz.Point((w[0]+w[2])/2, (w[1]+w[3])/2))]
    lines = []
    for w in sorted(words, key=lambda w: ((w[1]+w[3])/2, w[0])):
        y = (w[1]+w[3])/2
        hit = next((line for line in lines if abs(line[0]-y) < 2.5), None)
        if hit is None:
            hit = [y, []]
            lines.append(hit)
        hit[1].append(w)
    return [(y, " ".join(w[4] for w in sorted(ws, key=lambda w: w[0]))) for y, ws in lines]


def table_grid(item, pdf):
    """Use model cell geometry and native baselines to unmerge collapsed rows.

    Only split a predicted row when two or more non-spanning cells agree on
    multiple physical lines. Single wrapped headers/models do not trigger it.
    """
    data = item.data
    grid = [[""] * data.num_cols for _ in range(data.num_rows)]
    for cell in data.table_cells:
        for r in range(cell.start_row_offset_idx, cell.end_row_offset_idx):
            for c in range(cell.start_col_offset_idx, cell.end_col_offset_idx):
                grid[r][c] = cell.text
    if len(item.prov) != 1:
        return grid, 0
    page = pdf[item.prov[0].page_no-1]
    output, split_rows = [], 0
    for r, row in enumerate(grid):
        cells = [c for c in data.table_cells if c.start_row_offset_idx == r and c.row_span == 1 and c.col_span == 1]
        lines = {c.start_col_offset_idx: native_cell_lines(page, c.bbox) for c in cells if c.bbox is not None}
        multiline = [ls for col, ls in lines.items() if col > 0 and len(ls) > 1]
        if len(multiline) < 2 or r == 0:
            output.append(row)
            continue
        baselines = []
        for ls in multiline:
            for y, _ in ls:
                if not any(abs(y-b) < 2.5 for b in baselines):
                    baselines.append(y)
        baselines.sort()
        # Different cells must describe the same line positions, not only wrap.
        if not all(any(abs(y-b) < 2.5 for y, _ in ls) for b in baselines for ls in multiline[:2]):
            output.append(row)
            continue
        split_rows += len(baselines)-1
        for y in baselines:
            expanded = []
            for col, value in enumerate(row):
                ls = lines.get(col, [])
                if col == 0 and len(ls) == 1:
                    expanded.append(value)
                else:
                    expanded.append(" ".join(t for yy, t in ls if abs(yy-y) < 2.5))
            output.append(expanded)
    return output, split_rows


# Only execution, caching and reporting change in stage 1. Extraction rules below
# are the V1 rules; cached values use identical PyMuPDF arguments and flags.
def object_bytes(value, seen=None):
    """Conservative Python-object cache accounting, including embedded image bytes."""
    seen = set() if seen is None else seen
    identity = id(value)
    if identity in seen:
        return 0
    seen.add(identity)
    size = sys.getsizeof(value)
    if isinstance(value, dict):
        size += sum(object_bytes(k, seen) + object_bytes(v, seen) for k, v in value.items())
    elif isinstance(value, (list, tuple, set, frozenset)):
        size += sum(object_bytes(v, seen) for v in value)
    return size


class CachedPDF:
    """Document-scoped LRU: bound both page count and retained object bytes.

    Does not reuse full-page TextPages for clipped extractions: PyMuPDF ignores
    clip/flags with textpage=, which could alter V1's column reference scan.
    Oversized single entries are returned without caching. No global page cache.
    """
    def __init__(self, path, max_pages=2, max_mb=64):
        self.document = fitz.open(path)
        self.max_pages = max_pages
        self.limit = int(max_mb * 1024 * 1024)
        self.entries = OrderedDict()
        self.bytes = 0
        self.stats = Counter()

    def __len__(self):
        return len(self.document)

    def __getitem__(self, index):
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError(index)
        return CachedPage(self, index)

    def __iter__(self):
        for index in range(len(self)):
            yield self[index]

    def obtain(self, index, key, factory):
        fullkey = (index, key)
        if fullkey in self.entries:
            self.stats['hits'] += 1
            self.entries.move_to_end(fullkey)
            return self.entries[fullkey][0]
        self.stats['misses'] += 1
        value = factory()
        if not self.limit or not self.max_pages:
            return value
        size = object_bytes(value) + object_bytes(fullkey) + 256
        if size > self.limit:
            self.stats['oversized_entries_not_retained'] += 1
            return value
        # Enforce page-count LRU as well as byte LRU. Entry iteration order is
        # extraction recency; evict all representations of the oldest page.
        while self.entries and index not in {k[0] for k in self.entries} and len({k[0] for k in self.entries}) >= self.max_pages:
            oldest = next(iter(self.entries))[0]
            for oldkey in [k for k in self.entries if k[0] == oldest]:
                self.bytes -= self.entries.pop(oldkey)[1]
                self.stats['evictions'] += 1
        while self.entries and self.bytes + size > self.limit:
            _, (_, oldsize) = self.entries.popitem(last=False)
            self.bytes -= oldsize
            self.stats['evictions'] += 1
        self.entries[fullkey] = (value, size)
        self.bytes += size
        self.stats['peak_retained_bytes'] = max(self.stats['peak_retained_bytes'], self.bytes)
        return value

    def close(self):
        self.entries.clear()
        self.bytes = 0
        if not self.document.is_closed:
            self.document.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class CachedPage:
    def __init__(self, owner, index):
        self.owner, self.index = owner, index

    @property
    def rect(self):
        return self.owner.document[self.index].rect

    def get_text(self, option='text', *, clip=None, sort=False, **kwargs):
        # Unknown options bypass the cache rather than guessing their semantics.
        if kwargs:
            return self.owner.document[self.index].get_text(option, clip=clip, sort=sort, **kwargs)
        key = ('text', option, tuple(clip) if clip is not None else None, sort)
        return self.owner.obtain(self.index, key, lambda: self.owner.document[self.index].get_text(option, clip=clip, sort=sort))

    def get_image_info(self):
        return self.owner.obtain(self.index, ('image_info',), lambda: self.owner.document[self.index].get_image_info())

    def get_pixmap(self, **kwargs):
        # Preserve exact crop/scale/alpha. A pixmap is not retained by this cache.
        return self.owner.document[self.index].get_pixmap(**kwargs)


class ModelSession:
    """Sequential converter reuse; separate immutable options per OCR decision.

    At most two converters are retained (native/OCR). This avoids mutating a
    running pipeline's OCR policy. Both retain all original model defaults.
    """
    def __init__(self, device='auto', threads=4):
        self.device, self.threads = device, threads
        self.converters = {}
        self.last_timings = {}
        self.last_options = {}

    def parse(self, pdf_path):
        self.last_timings = {}
        start = time.perf_counter()
        import torch
        from docling.datamodel.accelerator_options import AcceleratorOptions
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode
        from docling.document_converter import DocumentConverter, PdfFormatOption
        self.last_timings['runtime_import_seconds'] = time.perf_counter() - start
        start = time.perf_counter()
        # Identical V1 decision and short circuit, including threshold 40.
        with fitz.open(pdf_path) as pdf:
            ocr_needed = any(len(page.get_text().strip()) < 40 for page in pdf)
        self.last_timings['ocr_decision_seconds'] = time.perf_counter() - start
        start = time.perf_counter()
        reused = ocr_needed in self.converters
        if not reused:
            torch.set_num_threads(self.threads)
            options = PdfPipelineOptions()
            options.do_ocr = ocr_needed
            options.do_table_structure = True
            options.table_structure_options.mode = TableFormerMode.ACCURATE
            options.do_formula_enrichment = True
            options.do_code_enrichment = False
            options.do_picture_description = False
            options.do_picture_classification = False
            options.generate_page_images = True
            options.generate_picture_images = True
            options.images_scale = 2.0
            if self.device in ('auto', 'cuda') and torch.cuda.is_available():
                total_vram = torch.cuda.get_device_properties(0).total_memory
                if total_vram <= 6 * 1024**3:
                    options.layout_batch_size = 1
                    options.table_batch_size = 1
                    options.ocr_batch_size = 1
                    logging.info('Low-VRAM CUDA device (%.2f GiB); using batch_size=1 for layout/table/ocr',
                                 total_vram / 1024**3)
            options.accelerator_options = AcceleratorOptions(num_threads=self.threads, device=self.device)
            options.code_formula_options.expansion_factor = 0.0
            converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
            # Public supported API: separate lazy model initialization from convert.
            converter.initialize_pipeline(InputFormat.PDF)
            self.converters[ocr_needed] = converter
            self.last_options[str(ocr_needed)] = options.model_dump(mode='json')
        self.last_timings['model_initialization_seconds'] = time.perf_counter() - start if not reused else 0.0
        self.last_timings['converter_reused'] = reused
        start = time.perf_counter()
        result = self.converters[ocr_needed].convert(Path(pdf_path))
        self.last_timings['conversion_seconds'] = time.perf_counter() - start
        status = str(result.status).lower()
        if 'success' not in status or 'partial' in status:
            raise RuntimeError('PDF conversion was incomplete: ' + str(result.status))
        for doc_item, _ in result.document.iterate_items():
            label_val = getattr(doc_item, 'label', None)
            label_str = str(getattr(label_val, 'value', label_val or '')).lower()
            if label_str == 'formula' and not latex_body(getattr(doc_item, 'text', '')):
                raise RuntimeError('Formula transcription is empty')
        return result.document, {'ocr_enabled': ocr_needed, 'device': self.device, 'threads': self.threads,
                                 'formula_model': 'docling-project/CodeFormulaV2', 'html_used': False,
                                 'document_remote_api_used': False}

    def close(self):
        self.converters.clear()
        gc.collect()
        release_cuda_cache()


def release_cuda_cache():
    # Do not import torch just to clean up a resume-only invocation.
    torch = sys.modules.get('torch')
    if torch is not None and torch.cuda.is_available():
        torch.cuda.empty_cache()


class ResourceMonitor:
    """Sample process RSS, plus PyTorch allocator peaks (not total device VRAM)."""
    def __init__(self):
        self.stop_event = threading.Event()
        self.thread = None
        self.process = None
        self.values = {'rss_peak_bytes': None, 'rss_end_bytes': None,
                       'cuda_peak_allocated_bytes': None, 'cuda_peak_reserved_bytes': None}
        try:
            import psutil
            self.process = psutil.Process()
        except ImportError:
            pass

    def start(self):
        if self.process:
            self.values['rss_peak_bytes'] = self.process.memory_info().rss
            def sample():
                while not self.stop_event.wait(0.1):
                    self.values['rss_peak_bytes'] = max(self.values['rss_peak_bytes'], self.process.memory_info().rss)
            self.thread = threading.Thread(target=sample, daemon=True)
            self.thread.start()
        torch = sys.modules.get('torch')
        if torch is not None and torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
        return self

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join()
        if self.process:
            self.values['rss_end_bytes'] = self.process.memory_info().rss
            self.values['rss_peak_bytes'] = max(self.values['rss_peak_bytes'], self.values['rss_end_bytes'])
        torch = sys.modules.get('torch')
        if torch is not None and torch.cuda.is_available():
            self.values['cuda_peak_allocated_bytes'] = torch.cuda.max_memory_allocated()
            self.values['cuda_peak_reserved_bytes'] = torch.cuda.max_memory_reserved()
        return self.values


def parse_pdf(pdf_path, device="auto", threads=4, session=None):
    """Supply a ModelSession to reuse models across multiple PDFs."""
    if session is not None:
        return session.parse(pdf_path)
    owned = ModelSession(device, threads)
    try:
        return owned.parse(pdf_path)
    finally:
        owned.close()


class Exporter:
    def __init__(self, pdf_path, document, out, settings=None, pdf=None):
        self.pdf_path, self.doc, self.out = Path(pdf_path), document, Path(out)
        self.pdf = pdf if pdf is not None else CachedPDF(pdf_path)
        self.timings = {}
        self.ref_ids = reference_ids(self.pdf)
        self.counter = Counter()
        self.parts, self.items, self.warnings = [], [], []
        self.pending_prose = ""
        self.deferred_assets = []
        self.settings = settings or {}
        # Restore compound-word hyphens only when an intact spelling is visible
        # elsewhere in this very PDF. No external dictionary or LLM is used.
        spellings=set(re.findall(r"\b[A-Za-z]{2,}(?:-[A-Za-z]{2,}){1,3}\b",
                                 "\n".join(p.get_text() for p in self.pdf)))
        self.hyphen_spellings={}
        for spelling in spellings:
            pieces=spelling.split("-")
            for joins in itertools.product(["", "-"], repeat=len(pieces)-1):
                variant=pieces[0]+"".join(j+p for j,p in zip(joins,pieces[1:]))
                if variant != spelling:
                    self.hyphen_spellings[variant]=spelling
        self.linked_caption_refs = set()
        self.linked_note_refs = set()
        self.extra_notes = {}
        title_candidates = [t for t in self.doc.texts if str(t.label) in {"title", "section_header"}
                            and t.prov and t.prov[0].page_no == 1]
        self.title_ref = title_candidates[0].self_ref if title_candidates else None
        for asset in [*self.doc.pictures, *self.doc.tables]:
            self.linked_caption_refs.update(r.cref for r in asset.captions)
            self.linked_note_refs.update(r.cref for r in asset.footnotes)
        # Table notes are often plain text, not linked footnotes.
        for table in self.doc.tables:
            if not table.prov:
                continue
            prov = table.prov[-1]
            box = fitz.Rect(bbox_top_left(prov, self.pdf))
            for t in self.doc.texts:
                if not t.prov or t.prov[0].page_no != prov.page_no or not t.text.lstrip().startswith(("*", "†")):
                    continue
                note_box = fitz.Rect(bbox_top_left(t.prov[0], self.pdf))
                if -1 <= note_box.y0-box.y1 <= 12 and note_box.x0 >= box.x0-5 and note_box.x1 <= box.x1+5:
                    self.extra_notes.setdefault(table.self_ref, []).append(t.text)
                    self.linked_note_refs.add(t.self_ref)

    def clean(self, text):
        text = re.sub(r"([a-z])-\s*\n\s*([a-z])", r"\1\2", text)
        text = re.sub(r"^([A-Z])\s+([A-Z]{2,})\b", r"\1\2", text)
        text=strip_citations(text, self.ref_ids, self.counter)
        for variant,spelling in sorted(self.hyphen_spellings.items(),key=lambda pair:len(pair[0]),reverse=True):
            # Protect math: changing a minus in LaTeX would change its meaning.
            parts,last=[],0
            for math in MATH.finditer(text):
                parts.extend([re.sub(r"\b"+re.escape(variant)+r"\b",spelling,text[last:math.start()]),math[0]])
                last=math.end()
            parts.append(re.sub(r"\b"+re.escape(variant)+r"\b",spelling,text[last:]))
            text="".join(parts)
        return text

    def emit(self, text):
        if text.strip():
            self.parts.append(text.strip())

    def flush_prose(self):
        if self.pending_prose:
            self.emit(self.pending_prose)
            self.pending_prose = ""
        for asset in self.deferred_assets:
            self.emit(asset)
        self.deferred_assets.clear()

    def emit_prose(self, text):
        if self.pending_prose:
            if self.pending_prose.endswith("-") and text[:1].islower():
                self.pending_prose = self.pending_prose[:-1] + text
            else:
                self.pending_prose += " " + text
                self.pending_prose = re.sub(r"\s+([,.;:])", r"\1", self.pending_prose)
            self.counter["continuation_blocks_joined"] += 1
        else:
            self.pending_prose = text
        if re.search(r'[.!?:;][\)\]"\u201d]*$', text):
            self.flush_prose()

    def emit_asset(self, text):
        # Keep a sentence continuous when a floating figure splits PDF columns.
        if self.pending_prose:
            self.deferred_assets.append(text)
        else:
            self.emit(text)

    def caption(self, item):
        return self.clean(" ".join(r.resolve(self.doc).text for r in item.captions))

    def table(self, item):
        self.counter["tables"] += 1
        number = self.counter["tables"]
        relative = f"tables/table_{number:03d}.txt"
        caption = self.caption(item)
        grid, split_rows = table_grid(item, self.pdf)
        headers = [self.clean(x) for x in grid[0]]
        rows = [[self.clean(x) for x in row] for row in grid[1:]]
        notes = self.clean(" ".join([*(r.resolve(self.doc).text for r in item.footnotes),
                                      *self.extra_notes.get(item.self_ref, [])]))
        stream = io.StringIO(newline="")
        if caption:
            stream.write(caption + "\n\n")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)
        if notes:
            stream.write("\nNotes: " + notes + "\n")
        (self.out/relative).write_text(stream.getvalue(), encoding="utf-8")
        self.emit_asset("[" + relative + "]")
        self.items.append({"kind": "table", "path": relative, "caption": caption,
                           "rows": len(rows), "columns": len(headers), "notes": notes,
                           "native_baseline_rows_restored": split_rows,
                           "locations": location(item, self.pdf), "review_required": True})

    def picture(self, item):
        self.counter["figures"] += 1
        relative = f"figures/fig_{self.counter['figures']:03d}.png"
        crop_locations = []
        # Model picture boxes can clip axis labels. Prefer full embedded panels
        # located above the linked caption, including PDF-rendered panel labels.
        if len(item.prov) == 1 and item.captions:
            pno = item.prov[0].page_no
            page = self.pdf[pno-1]
            cap_item = item.captions[0].resolve(self.doc)
            cap = fitz.Rect(bbox_top_left(cap_item.prov[0], self.pdf))
            floor = 40.0
            for other in self.doc.pictures:
                if other.self_ref == item.self_ref or not other.captions:
                    continue
                t = other.captions[0].resolve(self.doc)
                if t.prov[0].page_no != pno:
                    continue
                prev = fitz.Rect(bbox_top_left(t.prov[0],self.pdf))
                overlap = min(cap.x1,prev.x1)-max(cap.x0,prev.x0)
                if prev.y1 < cap.y0 and overlap > min(cap.width,prev.width)*.5:
                    floor = max(floor,prev.y1+1)
            panels = []
            for info in page.get_image_info():
                box = fitz.Rect(info["bbox"])
                if cap.x0-20 <= (box.x0+box.x1)/2 <= cap.x1+20 and box.y0 >= floor and box.y1 <= cap.y0:
                    panels.append(box)
            if panels:
                rect = fitz.Rect(panels[0])
                for panel in panels[1:]:
                    rect |= panel
                rect = fitz.Rect(max(0,rect.x0-3),max(floor,rect.y0-3),min(page.rect.width,rect.x1+3),cap.y0-2)
                page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),clip=rect,alpha=False).save(self.out/relative)
                crop_locations.append({"page":pno,"bbox":list(rect),"panel_count":len(panels)})
        if not crop_locations:
            image = item.get_image(self.doc)
            if image is None:
                raise RuntimeError("Detected picture has no image: " + item.self_ref)
            image.save(self.out/relative, format="PNG")
        caption = self.caption(item)
        self.emit_asset("[" + relative + "]" + ("\n\n" + caption if caption else ""))
        self.items.append({"kind": "figure", "path": relative, "caption": caption,
                           "locations": crop_locations or location(item, self.pdf), "review_required": True})

    def formula(self, item):
        self.flush_prose()
        tex = latex_body(item.text)
        if not tex:
            raise RuntimeError("Formula transcription is empty")
        raw_model_text = tex
        tex, corrections, agreement = reconcile_formula(tex, item.orig, item, self.pdf)
        self.counter["formula_glyph_corrections"] += len(corrections)
        self.counter["display_equations"] += 1
        self.emit("$$\n" + tex + "\n$$")
        self.items.append({"kind": "equation", "id": f"eq_{self.counter['display_equations']:03d}",
                           "locations": location(item, self.pdf), "review_required": True,
                           "transcription": "local formula recognition model + conservative native PDF glyph reconciliation",
                           "native_text": item.orig, "raw_model_latex": raw_model_text,
                           "native_glyph_agreement_before_reconciliation": agreement,
                           "glyph_corrections": corrections})

    def run(self):
        try:
            return self._run()
        finally:
            self.pdf.close()

    def _run(self):
        processing_start = time.perf_counter()
        for name in ("figures", "tables"):
            (self.out/name).mkdir(parents=True, exist_ok=True)
        skipping = None
        in_front_matter = any(re.match(r"^abstract\b", flat(t.text), re.I) for t in self.doc.texts)
        for item, level in self.doc.iterate_items():
            label = str(item.label).split(".")[-1].lower()
            text = getattr(item, "text", "")
            normalized = flat(text)
            is_title = item.self_ref == self.title_ref
            if REF.fullmatch(normalized):
                self.counter["references_sections_removed"] += 1
                break
            if ACK.fullmatch(normalized) or DEDICATION.fullmatch(normalized):
                skipping = level
                self.counter["acknowledgments_or_dedications_removed"] += 1
                continue
            if skipping is not None:
                if label in {"section_header", "title"} and level <= skipping:
                    skipping = None
                else:
                    continue
            if label in {"page_header", "page_footer"}:
                self.counter["headers_footers_removed"] += 1
                continue
            if item.self_ref in self.linked_caption_refs or item.self_ref in self.linked_note_refs:
                continue
            if in_front_matter and re.match(r"^abstract\b", normalized, re.I):
                in_front_matter = False
            if in_front_matter and label not in {"title", "picture", "table"} and not is_title:
                # For papers, omit author/affiliation lines before Abstract.
                self.counter["frontmatter_blocks_removed"] += 1
                continue
            if item.prov and item.prov[0].page_no == 1:
                if (re.match(r"^This (?:work|research|study) (?:is|was) (?:supported|funded)", normalized, re.I)
                    or ("@" in text and re.search(r"\b(?:are|is) with\b|e-?mail\s*:", text, re.I))):
                    self.counter["author_funding_footnotes_removed"] += 1
                    continue
            if normalized.isdigit() and item.prov:
                box = fitz.Rect(bbox_top_left(item.prov[0], self.pdf))
                height = self.pdf[item.prov[0].page_no-1].rect.height
                if box.y1 < 45 or box.y0 > height-35:
                    self.counter["page_numbers_removed"] += 1
                    continue
            if label == "picture":
                self.picture(item)
            elif label == "table":
                self.table(item)
            elif label == "formula":
                self.formula(item)
            elif label == "footnote":
                self.counter["non_table_footnotes_removed"] += 1
            elif label in {"title", "section_header"}:
                self.flush_prose()
                prefix = "# " if label == "title" or is_title else "## "
                self.emit(prefix + self.clean(text))
            elif text:
                enriched, recovered = inline_math_from_pdf(item, self.pdf, text)
                self.counter["inline_math_replacements"] += recovered
                special = re.match(r"^(Abstract|Index Terms)\s*[-—–:]\s*(.*)$", enriched, re.S|re.I)
                if special:
                    self.flush_prose()
                    self.emit("## " + special[1])
                    enriched = special[2]
                self.emit_prose(self.clean(enriched))
                self.counter["text_blocks"] += 1
        self.flush_prose()
        self.timings["postprocessing_body_seconds"] = time.perf_counter() - processing_start
        export_start = time.perf_counter()
        final = "\n\n".join(self.parts) + "\n"
        (self.out/"intermediate.md").write_text(final, encoding="utf-8")
        for item in self.items:
            if "path" in item:
                item["sha256"] = digest(self.out/item["path"])
                item["placeholder_char_offset"] = final.index("["+item["path"]+"]")
        versions = {}
        for name in ["docling", "docling-core", "docling-ibm-models", "transformers", "torch", "PyMuPDF"]:
            try:
                versions[name] = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                pass
        manifest = {"schema_version": 1, "script_version": VERSION,
                    "source_pdf": self.pdf_path.name, "source_pdf_sha256": digest(self.pdf_path),
                    "pdf_pages": len(self.pdf), "document_inputs": ["local_pdf"],
                    "settings": self.settings, "package_versions": versions,
                    "reading_order": "Docling layout/reading-order model, from PDF pages",
                    "reference_numbers_found": sorted(self.ref_ids), "items": self.items}
        write_json(self.out/"manifest.json", manifest)
        report = self.validate(final)
        write_json(self.out/"quality_report.json", report)
        self.timings["export_validation_seconds"] = time.perf_counter() - export_start
        return report

    def validate(self, text):
        errors = []
        for item in self.items:
            if "path" in item:
                p = self.out/item["path"]
                if not p.is_file() or p.stat().st_size == 0:
                    errors.append("Missing/empty asset " + item["path"])
                if text.count("[" + item["path"] + "]") != 1:
                    errors.append("Incorrect placeholder count " + item["path"])
        if URL.search(text):
            errors.append("HTTP URL remains")
        if re.search(r"^#+\s*(?:VI\.?\s*)?(?:Acknowledg(?:e)?ments|References)\s*$", text, re.I|re.M):
            errors.append("Excluded section remains")
        self.warnings.extend([
            "Formula LaTeX is generated from PDF crops; verify every equation against the PDF.",
            "Inline math in explicit native math fonts is recovered where possible; other fonts/scans still require review.",
            "Numeric citation removal is heuristic; review mathematical intervals and numeric bracket expressions.",
            "Table cell alignment, merged cells, units and notes require visual verification.",
            "Detected figure count may differ from numbered figure count if panels are split by the layout model.",
        ])
        return {"status": "checks_passed_review_required" if not errors else "failed",
                "statistics": dict(self.counter), "errors": errors, "warnings": self.warnings,
                "html_used": False, "gpt_api_used": False,
                "manual_review_required": True}


def atomic_json(path, value):
    import tempfile
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def environment_versions():
    versions = {}
    for name in ['docling', 'docling-slim', 'docling-core', 'docling-ibm-models', 'torch',
                 'torchvision', 'transformers', 'PyMuPDF', 'pylatexenc', 'onnxruntime']:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def inventory(directory):
    return {str(p.relative_to(directory)): {'bytes': p.stat().st_size, 'sha256': digest(p)}
            for p in sorted(Path(directory).rglob('*')) if p.is_file()}


def inventory_matches(directory, expected):
    try:
        required = {'intermediate.md', 'parsed_document.json', 'manifest.json', 'quality_report.json'}
        if not required.issubset(expected) or not (directory/'figures').is_dir() or not (directory/'tables').is_dir():
            return False
        if inventory(directory) != expected:
            return False
        report = json.loads((directory/'quality_report.json').read_text(encoding='utf-8'))
        return report.get('errors') == [] and report.get('status') == 'checks_passed_review_required'
    except (OSError, ValueError):
        return False


class OutputLock:
    """OS advisory lock; released automatically even if the process is killed.

    Lock files remain in the state directory to avoid unlink/recreate races.
    Linux/macOS use flock; Windows uses a one-byte msvcrt file lock.
    """
    def __init__(self, path):
        self.path = path
        self.stream = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.stream = self.path.open('a+b')
        try:
            if os.name == 'nt':
                import msvcrt
                self.stream.seek(0, os.SEEK_END)
                if self.stream.tell() == 0:
                    self.stream.write(b'0')
                    self.stream.flush()
                self.stream.seek(0)
                msvcrt.locking(self.stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self.stream.close()
            self.stream = None
            raise RuntimeError('Output is already locked: ' + str(self.path)) from exc
        return self

    def __exit__(self, *args):
        if self.stream is not None:
            # Closing the descriptor releases the OS lock, including on errors.
            self.stream.close()
            self.stream = None


def process_one(pdf_path, out, session, cache_pages=2, cache_mb=64):
    """One transactional PDF; unfinished documents restart from their PDF input.

    Resume granularity is a completed PDF, not a partially recognized page.
    Unowned/changed completed outputs are never silently overwritten.
    """
    import shutil
    pdf_path, out = Path(pdf_path).resolve(), Path(out).resolve()
    started = time.perf_counter()
    record = {'source_pdf': str(pdf_path), 'output': str(out), 'status': 'failed', 'pdf_pages': None,
              'model_initialization_seconds': None, 'conversion_seconds': None,
              'postprocessing_seconds': None, 'export_validation_seconds': None}
    document = exporter = None
    session.last_timings = {}
    monitor = ResourceMonitor().start()
    state_path = None
    state = None
    try:
        key = hashlib.sha256(str(out).encode()).hexdigest()[:24]
        state_path = out.parent/'.pdf_v2_state'/(key + '.json')
        stage = out.with_name('.' + out.name + '.v2-partial')
        with OutputLock(state_path.with_suffix('.lock')):
            fingerprint = {'source_pdf_sha256': digest(pdf_path), 'source_pdf_name': pdf_path.name,
                           'script_sha256': digest(Path(__file__)), 'packages': environment_versions(),
                           'device': session.device, 'threads': session.threads}
            if state_path.exists():
                state = json.loads(state_path.read_text(encoding='utf-8'))
                if state.get('output') != str(out) or state.get('stage') != str(stage):
                    raise RuntimeError('Output state ownership mismatch')
            if out.exists() and any(out.iterdir()):
                if (state and state.get('fingerprint') == fingerprint and
                    state.get('status') in {'success', 'ready'} and inventory_matches(out, state.get('artifacts', {}))):
                    # Handles interruption after rename but before success marker.
                    state['status'] = 'success'
                    atomic_json(state_path, state)
                    record.update(status='skipped_success', pdf_pages=state.get('pdf_pages'))
                else:
                    raise RuntimeError('Output exists but is unowned, changed, or incomplete; use a new --out directory: ' + str(out))
            else:
                if stage.exists():
                    if not state:
                        raise RuntimeError('Unowned partial directory; inspect before removing: ' + str(stage))
                    shutil.rmtree(stage)
                stage.mkdir(parents=True)
                state = {'status': 'in_progress', 'output': str(out), 'stage': str(stage), 'fingerprint': fingerprint}
                atomic_json(state_path, state)
                with fitz.open(pdf_path) as source:
                    record['pdf_pages'] = len(source)
                phase = time.perf_counter()
                document, settings = session.parse(pdf_path)
                record.update(session.last_timings)
                record['docling_total_seconds'] = time.perf_counter() - phase
                phase = time.perf_counter()
                document.save_as_json(stage/'parsed_document.json')
                checkpoint_seconds = time.perf_counter() - phase
                with CachedPDF(pdf_path, cache_pages, cache_mb) as cached:
                    phase = time.perf_counter()
                    exporter = Exporter(pdf_path, document, stage, settings, pdf=cached)
                    init_seconds = time.perf_counter() - phase
                    report = exporter.run()
                    record['postprocessing_seconds'] = init_seconds + exporter.timings['postprocessing_body_seconds']
                    record['export_validation_seconds'] = checkpoint_seconds + exporter.timings['export_validation_seconds']
                    record['checkpoint_export_seconds'] = checkpoint_seconds
                    record['page_cache'] = dict(cached.stats)
                if report['errors']:
                    raise RuntimeError('Output validation failed: ' + '; '.join(report['errors']))
                phase = time.perf_counter()
                state.update(status='ready', artifacts=inventory(stage), pdf_pages=record['pdf_pages'])
                atomic_json(state_path, state)
                if out.exists():
                    out.rmdir()  # Only an empty final directory can reach here.
                stage.rename(out)
                state['status'] = 'success'
                atomic_json(state_path, state)
                record['commit_verification_seconds'] = time.perf_counter() - phase
                record['status'] = 'success'
    except Exception as exc:
        record['error'] = f'{type(exc).__name__}: {exc}'
        record['failure_timings'] = dict(session.last_timings)
        logging.exception('PDF failed: %s', pdf_path)
        # Preserve ready/success state; it may describe valid prior output or a
        # completed rename awaiting a commit marker. Partial output stays hidden.
        # The per-PDF lock has already been released here. Do not mutate state
        # outside that lock: another process may have started a safe restart.
        # in_progress is deliberately resumable, just like an interrupted run.
        # A failed pipeline is discarded before the next PDF to avoid stale state.
        session.close()
    finally:
        if exporter is not None:
            exporter.pdf.close()
        exporter = document = None
        gc.collect()
        record['memory'] = monitor.stop()
        record['total_seconds'] = time.perf_counter() - started
        pages = record.get('pdf_pages')
        record['seconds_per_page'] = record['total_seconds'] / pages if pages else None
    return record


def run_batch(jobs, report_path, device='auto', threads=4, cache_pages=2, cache_mb=64):
    session = ModelSession(device, threads)
    started = time.perf_counter()
    report = {'script_version': VERSION, 'platform': platform.platform(), 'python': sys.version,
              'packages': environment_versions(), 'device': device, 'threads': threads,
              'cache_pages': cache_pages, 'cache_mb': cache_mb, 'document_concurrency': 1,
              'measurements': 'wall time; conversion includes all Docling stages, not pure GPU kernel time',
              'documents': []}
    def save_report():
        counts = Counter(r['status'] for r in report['documents'])
        successful = [r for r in report['documents'] if r['status'] == 'success']
        pages = sum(r.get('pdf_pages') or 0 for r in successful)
        work_seconds = sum(r['total_seconds'] for r in successful)
        report['summary'] = {'seconds': time.perf_counter() - started, 'counts': dict(counts),
                             'processed_pages': pages,
                             'processed_seconds_per_page': work_seconds / pages if pages else None,
                             'phase_totals_seconds': {key: sum(r.get(key) or 0 for r in successful)
                                 for key in ('model_initialization_seconds', 'conversion_seconds',
                                             'postprocessing_seconds', 'export_validation_seconds')}}
        report['effective_pipeline_options'] = session.last_options
        atomic_json(report_path, report)
    try:
        for source, out in jobs:
            record = process_one(source, out, session, cache_pages, cache_mb)
            report['documents'].append(record)
            save_report()
            print(json.dumps(record, ensure_ascii=False), flush=True)
    finally:
        session.close()
        save_report()
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description='V2 stage 1: local PDF(s), sequential reusable local models, bounded cache and safe resume.')
    parser.add_argument('pdf', type=Path, help='Local PDF or directory containing PDFs')
    parser.add_argument('--out', type=Path, help='Single PDF: exact output directory; batch: output root')
    parser.add_argument('--device', default='auto', choices=['auto', 'cpu', 'cuda', 'mps'])
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--cache-pages', type=int, default=2)
    parser.add_argument('--cache-mb', type=float, default=64)
    parser.add_argument('--recursive', action='store_true', help='Include nested PDF directories')
    parser.add_argument('--report', type=Path, help='Performance report path outside per-PDF outputs')
    args = parser.parse_args(argv)
    if args.threads < 1 or args.cache_pages < 0 or not math.isfinite(args.cache_mb) or args.cache_mb < 0:
        parser.error('threads must be positive; cache limits must be finite and nonnegative')
    if args.pdf.is_file() and args.pdf.suffix.lower() == '.pdf':
        out = args.out or args.pdf.with_name(args.pdf.stem)
        jobs = [(args.pdf, out)]
        report_path = args.report or out.with_name(out.name + '_performance.json')
    elif args.pdf.is_dir():
        root = args.out or args.pdf.with_name(args.pdf.name + '_intermediate')
        sources = sorted(p for p in (args.pdf.rglob('*') if args.recursive else args.pdf.iterdir())
                         if p.is_file() and p.suffix.lower() == '.pdf')
        jobs = [(p, root/p.relative_to(args.pdf).parent/p.stem) for p in sources]
        report_path = args.report or root/'batch_performance.json'
    else:
        parser.error('Supply an existing local PDF or PDF directory')
    if not jobs:
        parser.error('No PDF files found')
    destinations = [str(out.resolve()).casefold() for _, out in jobs]
    if len(set(destinations)) != len(destinations):
        parser.error('PDF names would collide in output; rename them before processing')
    for source, out in jobs:
        if report_path.resolve() == source.resolve() or report_path.resolve().is_relative_to(out.resolve()):
            parser.error('Performance report must be outside source files and per-PDF output directories')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    report = run_batch(jobs, report_path, args.device, args.threads, args.cache_pages, args.cache_mb)
    print(json.dumps({'performance_report': str(report_path.resolve()), **report['summary']}, ensure_ascii=False, indent=2))
    return 1 if report['summary']['counts'].get('failed') else 0


if __name__ == '__main__':
    raise SystemExit(main())