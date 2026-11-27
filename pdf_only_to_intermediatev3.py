#!/usr/bin/env python3
"""Local PDF to intermediate Markdown, structured JSON, tables and figures.

V3 uses Docling for extraction and PyMuPDF for independent page evidence.
Run with --help for the single-file and sequential batch interface.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, asdict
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


VERSION = "3.0.0"
MATH = re.compile(r"\$\$.*?\$\$|(?<!\\)\$(?:\\.|[^$])*?(?<!\\)\$", re.S)
REF = re.compile(r"^(?:(?:[IVXLCDM]+|\d+(?:\.\d+)*)[.\s]+)?(?:references|bibliography)\s*[:.]?$", re.I)


def flat(text):
    return re.sub(r"\s+", " ", str(text).replace("\u00a0", " ")).strip()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path, value):
    with Path(path).open("w", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def bbox_top_left(prov, pdf):
    box = prov.bbox
    coords = [float(box.l), float(box.t), float(box.r), float(box.b)]
    if str(box.coord_origin).lower().endswith("bottomleft"):
        height = pdf[prov.page_no - 1].rect.height
        coords = [box.l, height-box.t, box.r, height-box.b]
    return list(fitz.Rect(coords).normalize())


def location(item, pdf):
    return [{"page": p.page_no, "bbox": bbox_top_left(p, pdf)} for p in item.prov]


# Bibliography and paragraph decisions use document order, never an x midpoint.
REFERENCE_ENTRY = re.compile(r"^\s*(?:\[(\d{1,5})\]|(\d{1,5})[.)])\s*")
BIB_SIGNAL = re.compile(
    r"\b(?:doi|isbn|arxiv|proceedings|journal|transactions|university press|vol\.|pp\.|"
    r"et al\.|19\d{2}|20\d{2})\b|https?://", re.I)
AUTHOR = re.compile(r"^(?:[A-Z]\.[ -]*){1,4}[A-Z][\w’'-]+|^[A-Z][\w’'-]+,\s+[A-Z]\.")
CHAPTER = re.compile(r"^(?:chapter\s+[\dIVXLCDM]+\b|part\s+[\dIVXLCDM]+\b)", re.I)
APPENDIX = re.compile(r"^append(?:ix|ices)(?:\s|[:.—-]|$)", re.I)
BIB_PROSE = re.compile(r"^(?:we|this|the|these|let|assume|given|note that|in (?:this|the))\b", re.I)
BIB_STRONG_SIGNAL = re.compile(r"https?://|\b(?:doi|isbn|arxiv|proceedings|journal|transactions|"
                               r"university press|vol\.|pp\.)", re.I)
CONTENTS_HEADING = re.compile(r"^(?:table of contents|contents)$", re.I)
INDEX_HEADING = re.compile(r"^(?:subject index|alphabetical index|index)$", re.I)
CONTENTS_ROW = re.compile(r"^.{3,110}(?:[.·]\s*){3,}(?:\d{1,5}|[ivxlcdm]{1,8})$", re.I)
INDEX_ROW = re.compile(r"^[A-Za-z][^=;?!]{2,90},?\s+\d{1,5}(?:[-–,]\s*\d{1,5})+$")
BIB_WRAPPED = re.compile(
    r"^(?:https?://|doi\s*:|arXiv\s*:|pp\.\s*\d|vol\.\s*\d|no\.\s*\d|"
    r"(?:19|20)\d{2}[.,)]?$|[,;])", re.I)
MATH_CONTEXT = re.compile(
    r"\b(?:range|interval|domain|index|indices|bounds?|vector|matrix|array|coordinate\w*|"
    r"sequence|set|tuple|element|column|row|tap|bin|sample|state|value|point|between|"
    r"equals?|denoted|defined|integer|axis|from)\b[^.!?;]{0,25}$", re.I)
CITATION_CUE = re.compile(
    r"(?:\b(?:cited in|references?|refs\.?|following|as (?:shown|reported|described|"
    r"discussed|proposed|demonstrated|defined) in|(?:reported|proposed|introduced|"
    r"published) (?:in|by)|see(?: also)?|et al\.))\s*$", re.I)
SAFE_BRACKETS = re.compile(r"(?<!\\)(?:\[\s*\d+(?:\s*[,;–—-]\s*\d+)*\s*\])")
PROTECTED = re.compile(MATH.pattern + r"|\\\[.*?\\\]|\\\(.*?\\\)", re.S)


def label_of(item):
    label = getattr(item, "label", "")
    return str(getattr(label, "value", label)).lower().split(".")[-1]


def item_text(item):
    text = getattr(item, "text", "") or ""
    if label_of(item) == "list_item" and getattr(item, "enumerated", False):
        original = getattr(item, "orig", "") or ""
        marker = REFERENCE_ENTRY.match(original)
        if marker and not REFERENCE_ENTRY.match(text):
            return marker[0].strip() + " " + text
        marker = getattr(item, "marker", "")
        if REFERENCE_ENTRY.fullmatch(marker) and not REFERENCE_ENTRY.match(text):
            return marker + " " + text
    return text


def bracket_numbers(expression):
    numbers = set()
    for part in re.split(r"[,;]", expression[1:-1]):
        digits = re.findall(r"\d+", part)
        if not digits or any(len(value) > 5 for value in digits):
            return set()
        endpoints = [int(value) for value in digits]
        if len(endpoints) == 1:
            numbers.add(endpoints[0])
        elif not 0 <= endpoints[1] - endpoints[0] <= 100:
            return set()
        else:
            numbers.update(range(endpoints[0], endpoints[1] + 1))
    return numbers


def citation_cleanup(text, known, context, audit):
    """Log every candidate; strip only supported numeric citations in prose."""
    events, pieces, last = [], [], 0
    protected = iter(PROTECTED.finditer(text))
    span = next(protected, None)
    for match in SAFE_BRACKETS.finditer(text):
        while span and span.end() <= match.start():
            span = next(protected, None)
        expression = match[0]
        left = text[max(0, match.start()-90):match.start()]
        right = text[match.end():match.end()+25]
        numbers = bracket_numbers(expression)
        if span and match.start() < span.end() and match.end() > span.start():
            rule = "latex_protection"
        elif context["kind"] != "prose":
            rule = "non_prose_protection"
        elif not numbers or 0 in numbers or not numbers <= known:
            rule = "unverified_reference_numbers"
        elif (left and (left[-1].isalnum() or left[-1] in "_([{=")
              or re.match(r"\s*[][=+*/^_<>−×∈]", right)
              or MATH_CONTEXT.search(left)):
            rule = "possible_mathematics"
        elif CITATION_CUE.search(left):
            # A dangling citation lead-in can change the meaning/grammar.
            if re.search(r"\b(?:in|by|following|see(?: also)?|references?|refs\.?)\s*$", left, re.I):
                rule = "citation_is_sentence_operand"
            else:
                rule = "verified_attribution"
        elif (re.fullmatch(r"\[\s*\d+\s*\]", expression)
              and re.search(r"\b(?:literature|previous work|prior work|previous studies|"
                            r"earlier studies|published work|related work)\s*$", left, re.I)
              and (not right or re.match(r"\s*[.,;:!?)]", right))):
            rule = "verified_literature_context"
        else:
            rule = "ambiguous_numeric_bracket"
        removed = rule in {"verified_attribution", "verified_literature_context"}
        if removed:
            end = match.start()
            if not right or re.match(r"\s*[.,;:!?)]", right):
                while end > last and text[end-1] in " \t":
                    end -= 1
            elif left.endswith((" ", "\t")) and right.startswith((" ", "\t")):
                end -= 1
            pieces.append(text[last:end])
            last = match.end()
        events.append({**context, "expression": expression, "decision": "removed" if removed else "retained",
                       "rule": rule, "original_context": text[max(0, match.start()-120):match.end()+120],
                       "before_offset": match.start(), "reference_numbers": sorted(numbers)})
    pieces.append(text[last:])
    cleaned = "".join(pieces)
    # Only normalize plain whitespace. Preserve bytes inside math delimiters.
    pieces, last = [], 0
    for match in PROTECTED.finditer(cleaned):
        pieces.extend([re.sub(r"\s+", " ", cleaned[last:match.start()]), match[0]])
        last = match.end()
    pieces.append(re.sub(r"\s+", " ", cleaned[last:]))
    cleaned = "".join(pieces).strip()
    for event in events:
        original = event.pop("before_offset")
        prefix = text[max(0, original-24):original].strip()
        index = cleaned.find(prefix) if prefix else -1
        if len(cleaned) <= 320:
            event["cleaned_context"] = cleaned
        elif index >= 0:
            event["cleaned_context"] = cleaned[max(0, index-100):index+190]
        else:
            event["cleaned_context"] = None
        audit(event)
    return cleaned


def item_key(item, namespace):
    return f"{namespace}:{item.self_ref}" if namespace else item.self_ref


def heading_depth(item, traversal_level):
    # Docling's SectionHeaderItem.level represents logical depth. Tree depth
    # also contains layout groups, so it is only a fallback.
    level = getattr(item, "level", None)
    return max(1, min(5, level if isinstance(level, int) and level > 0 else traversal_level or 1))


class SectionIndex:
    """Streaming whole-document section and reference analysis across ranges."""

    def __init__(self, profile="generic"):
        self.profile = profile
        self.sections = []
        self.removed = {}
        self.references = {}
        self.bibliographies = []
        self.warnings = []
        self._scope_bibliographies = Counter()
        self._scope = "document"
        self._bibliography = None
        self._unconfirmed = None
        self._entry_page = None
        self.suspect_order = []
        self._previous = None
        self.margin_keys = {}
        self._front_index = None

    def margin_label(self, item, positions, facts):
        text = flat(getattr(item, "text", ""))
        if not text or not positions:
            return None
        p = positions[0]
        y0, y1 = p["bbox"][1::2]
        height = facts[p["page"]-1].height
        side = "top" if y1 < min(45, height*.09) else "bottom" if y0 > height-min(40, height*.09) else None
        if not side:
            return None
        if text.isdecimal() and len(text) <= 7:
            return (side, "number")
        if label_of(item) in {"page_header", "page_footer"}:
            return (side, text.casefold())
        return None

    def check_contents_or_index(self, label, raw, key, page, page_count):
        """Require several matching rows after a structured, well-placed heading."""
        if self.profile not in {"book", "report"}:
            return
        text = flat(raw)
        start = None
        if page and label in {"title", "section_header"}:
            if page <= max(3, page_count*.16) and CONTENTS_HEADING.fullmatch(text):
                start = "table_of_contents"
            elif page >= page_count*.65 and INDEX_HEADING.fullmatch(text):
                start = "alphabetical_index"
        if start:
            self._finish_front_index()
            self._front_index = {"kind": start, "heading_id": key, "page": page, "rows": [], "count": 0}
        elif self._front_index and text and label not in {"page_header", "page_footer"}:
            current = self._front_index
            pattern = CONTENTS_ROW if current["kind"] == "table_of_contents" else INDEX_ROW
            lines = [flat(line) for line in raw.splitlines() if flat(line)]
            if (label in {"text", "list_item", "paragraph"} and lines and all(pattern.fullmatch(line) for line in lines)
                and page and (not current["rows"] or page <= current["rows"][-1][1]+1)):
                current["rows"].append((key, page))
                current["count"] += len(lines)
            else:
                self._finish_front_index()

    def _finish_front_index(self):
        if not self._front_index:
            return
        current = self._front_index
        self._front_index = None
        kind = current["kind"]
        if current["count"] >= 3:
            self.removed[current["heading_id"]] = f"{kind}_heading"
            self.removed.update((key, f"{kind}_entry") for key, _ in current["rows"])
        else:
            self.warnings.append({"item_id": current["heading_id"], "page": current["page"],
                                  "reason": f"unconfirmed_{kind}_retained"})

    def scan(self, item, level, namespace, pdf, facts):
        raw = item_text(item)
        label, text = label_of(item), flat(raw)
        key = item_key(item, namespace)
        positions = location(item, pdf)
        page = positions[0]["page"] if positions else None
        self.check_contents_or_index(label, raw, key, page, len(facts))
        margin = self.margin_label(item, positions, facts)
        if margin:
            self.margin_keys.setdefault(margin, set()).add((page, int(text) if margin[1] == "number" and text.isdecimal() else None))
        box = fitz.Rect(positions[0]["bbox"]) if positions else None
        structured = label in {"title", "section_header"}
        ref_heading = bool(REF.fullmatch(text)) and label in {"title", "section_header", "text"}
        structural_boundary = bool((CHAPTER.match(text) or APPENDIX.match(text)) and
                                   (structured or (len(text) <= 110 and label == "text"
                                    and not re.search(r"[.!?]$", text))))
        if label in {"text", "section_header", "title", "list_item"} and box:
            if self._previous:
                prev_page, prev_box, prev_key = self._previous
                x_intersection = min(box.x1, prev_box.x1) - max(box.x0, prev_box.x0)
                # Upward jumps in disjoint columns are expected. Flag a
                # strong reversal only for similarly aligned, overlapping lanes.
                if (page == prev_page and abs(box.x0-prev_box.x0) < 28
                    and x_intersection > min(box.width, prev_box.width)*.65
                    and box.y1+28 < prev_box.y0):
                    self.suspect_order.append({"page": page, "previous": prev_key, "item": key})
            self._previous = (page, box, key)

        if self._unconfirmed and ref_heading:
            self._warn_unconfirmed()
        if ref_heading:
            self._bibliography = None
            native_heading = bool(page and facts[page-1].native_reliable and box and
                                  REF.fullmatch(flat(pdf[page-1].get_text(clip=box+(-2,-2,2,2)))))
            self._unconfirmed = {"heading": text, "heading_id": key, "page": page,
                                 "scope": self._scope, "native_heading_match": native_heading,
                                 "structured_heading": structured}
            return
        if label in {"page_header", "page_footer"}:
            return
        if (structured or structural_boundary) and text:
            self._warn_unconfirmed()
            self._bibliography = None
            self._entry_page = None
            if CHAPTER.match(text) or APPENDIX.match(text):
                self._scope = key
            self.sections.append({"item_id": key, "text": text, "page": page,
                                  "depth": heading_depth(item, level), "scope": self._scope,
                                  "appendix": bool(APPENDIX.match(text))})
            return
        match = REFERENCE_ENTRY.match(text)
        payload = text[match.end():] if match else text
        signal = bool(BIB_SIGNAL.search(payload))
        author = bool(AUTHOR.match(payload))
        eligible = label in {"text", "list_item", "reference", "paragraph"}
        native_entry = bool(self._unconfirmed and match and page and box and facts[page-1].native_reliable and
                            REFERENCE_ENTRY.match(flat(pdf[page-1].get_text(clip=box+(-2,-2,2,2)))))
        # A short structured header alone never establishes a bibliography.
        confirmed_entry = eligible and not BIB_PROSE.match(payload) and (
            (bool(match) and (author or (signal and BIB_STRONG_SIGNAL.search(payload) and "," in payload)
                              or (native_entry and '\u201c' in payload and signal)))
            or (author and signal))
        continuation_lines = raw.splitlines()[1:]
        if confirmed_entry and any(APPENDIX.match(line.strip()) or CHAPTER.match(line.strip())
                                   or BIB_PROSE.match(line.strip()) for line in continuation_lines):
            confirmed_entry = False
            self.warnings.append({"item_id": key, "page": page, "reason": "mixed_bibliography_block_retained"})
        if self._unconfirmed:
            if confirmed_entry:
                self._bibliography = {**self._unconfirmed, "entry_count": 0, "numbers": set(),
                                      "end_page": page}
                self.bibliographies.append(self._bibliography)
                self._scope_bibliographies[self._bibliography["scope"]] += 1
                self.removed[self._unconfirmed["heading_id"]] = "confirmed_bibliography_heading"
                self._unconfirmed = None
            elif text or not eligible:
                self._warn_unconfirmed()
        if not self._bibliography:
            return
        if confirmed_entry:
            # A Docling text item may contain several references separated by
            # physical line breaks. Never use an interior number as a start
            # without reference evidence on its own line.
            entry_numbers = set()
            if match:
                entry_numbers.add(int(match[1] or match[2]))
            for line in continuation_lines:
                secondary = REFERENCE_ENTRY.match(line)
                if secondary and (BIB_SIGNAL.search(line[secondary.end():]) or AUTHOR.match(line[secondary.end():])):
                    entry_numbers.add(int(secondary[1] or secondary[2]))
            self._bibliography["numbers"].update(n for n in entry_numbers if n > 0)
            self._bibliography["entry_count"] += 1
            self._entry_page = page
            reason = "bibliography_entry"
        elif eligible and self._entry_page and page in {self._entry_page, self._entry_page+1} and BIB_WRAPPED.match(text):
            reason = "bibliography_entry_continuation"
            self._entry_page = page
        else:
            if text or label in {"formula", "picture", "table"}:
                self.warnings.append({"item_id": key, "page": page,
                                      "reason": "bibliography_ended_at_unclassified_content"})
                self._bibliography = None
            return
        self.removed[key] = reason
        self._bibliography["end_page"] = page

    def _warn_unconfirmed(self):
        if self._unconfirmed:
            self.warnings.append({**self._unconfirmed, "reason": "unconfirmed_bibliography_retained"})
            self._unconfirmed = None

    def finish(self):
        self._warn_unconfirmed()
        self._finish_front_index()
        for bibliography in self.bibliographies:
            scope = bibliography["scope"]
            bibliography["numbers"] = sorted(bibliography["numbers"])
            if self._scope_bibliographies[scope] == 1:
                self.references[scope] = set(bibliography["numbers"])
            else:
                self.warnings.append({"scope": scope, "reason": "multiple_bibliographies_in_scope_citations_retained"})
        # A sole global bibliography may support chapter citations only if
        # there is no chapter bibliography anywhere in the document.
        if set(self._scope_bibliographies) == {"document"}:
            for section in self.sections:
                self.references.setdefault(section["scope"], self.references.get("document", set()))
        return self


def latex_body(text):
    text = text.strip()
    for left, right in [("$$", "$$"), (r"\[", r"\]"), ("$", "$")]:
        if text.startswith(left) and text.endswith(right):
            text = text[len(left):-len(right)].strip()
            break
    text = re.sub(r"</?formula>", "", text).strip()
    return text


def canonical_native(text):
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


def add_equation_tag(tex, number, corrections):
    if number and not re.search(r"\\tag\*?\s*\{", tex):
        tex += r" \tag{" + number + "}"
        corrections.append({"before": "(" + number + ")", "after": r"\tag{" + number + "}",
                            "reason": "separate right-side native equation number"})
    return tex


def reconcile_formula(tex, original, item, pdf, number=None):
    """Conservatively reconcile a few OCR leaf errors with native PDF glyphs.

    Never builds a formula from an external source. Only high-agreement strings
    allow small local edits; raw model output and all edits are retained in manifest.
    Scanned PDFs without trustworthy native text bypass this step.
    """
    corrections = []
    if number:
        digits = r"\s*".join(number)
        label = r"\(\s*" + digits + r"\s*\)"
        tex = re.sub(r"\\text\s*\{\s*" + label + r"\s*\}", "", tex)
        tex = re.sub(r"(?:\\qquad|\\quad|\\[;,])\s*" + label + r"\s*$", "", tex).strip()
    native = canonical_native(re.sub(r"\(\d+\)\s*$", "", original) if number else original)
    raw, _ = canonical_latex(tex)
    agreement = SequenceMatcher(None, raw, native, autojunk=False).ratio()
    # A valid text layer can still have malformed mappings in a math font.
    # In that case a geometrically separated tag is the only native change.
    if agreement < .90:
        return add_equation_tag(tex, number, corrections), corrections, round(agreement, 4)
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
    return add_equation_tag(tex, number, corrections), corrections, round(agreement, 4)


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
    for raw,tex in sorted(set(candidates), key=lambda pair: (-len(pair[0]), pair)):
        if not tex or "$" in tex:
            continue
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


def table_grid(item, pdf, native_ok=True):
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
    if not native_ok or len(item.prov) != 1:
        return grid, 0
    page = pdf[item.prov[0].page_no-1]
    output, split_rows = [], 0
    cells_by_row = {}
    for cell in data.table_cells:
        if cell.row_span == 1 and cell.col_span == 1:
            cells_by_row.setdefault(cell.start_row_offset_idx, []).append(cell)
    for r, row in enumerate(grid):
        cells = cells_by_row.get(r, ())
        lines = {}
        for cell in cells:
            if cell.bbox is not None:
                bbox = cell.bbox
                if str(bbox.coord_origin).lower().endswith("bottomleft"):
                    bbox = bbox.to_top_left_origin(page.rect.height)
                lines[cell.start_col_offset_idx] = native_cell_lines(page, bbox)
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

    def get_drawings(self):
        return self.owner.obtain(self.index, ("drawings",), lambda: self.owner.document[self.index].get_drawings())

    def get_pixmap(self, **kwargs):
        # Preserve exact crop/scale/alpha. A pixmap is not retained by this cache.
        return self.owner.document[self.index].get_pixmap(**kwargs)


@dataclass(frozen=True)
class ProcessingOptions:
    ocr: str = "auto"
    document_type: str = "auto"
    chunk: str = "auto"
    chunk_pages: int | None = None


@dataclass(frozen=True)
class PageEvidence:
    page: int
    width: float
    height: float
    rotation: int
    native_text_chars: int
    damaged_chars: int
    image_coverage: float
    body_chars: int
    text_blocks: int
    classification: str
    native_reliable: bool
    ocr_candidate: bool


def damaged_character(char):
    return char == "\ufffd" or unicodedata.category(char) in {"Co", "Cs", "Cc"}


def image_coverage(page):
    # Raster bitmap coverage is a union estimate on a fixed grid. Overlapping
    # images cannot push it past 100%, and tiled scans count as a single area.
    edge = 64
    viewport = page.rect * page.derotation_matrix
    grid = [0] * edge
    for info in page.get_image_info():
        rect = fitz.Rect(info["bbox"]) & viewport
        if rect.is_empty:
            continue
        x0 = max(0, int((rect.x0-viewport.x0)/viewport.width*edge+0.5))
        x1 = min(edge, int((rect.x1-viewport.x0)/viewport.width*edge+0.5))
        y0 = max(0, int((rect.y0-viewport.y0)/viewport.height*edge+0.5))
        y1 = min(edge, int((rect.y1-viewport.y0)/viewport.height*edge+0.5))
        bits = ((1 << max(0, x1-x0)) - 1) << x0
        for row in range(y0, y1):
            grid[row] |= bits
    return sum(row.bit_count() for row in grid)/(edge*edge)


def inspect_page(page):
    blocks = [b for b in page.get_text("blocks", flags=fitz.TEXTFLAGS_BLOCKS & ~fitz.TEXT_PRESERVE_IMAGES)
              if b[6] == 0]
    text = "".join(c for block in blocks for c in block[4] if not c.isspace())
    height = (page.rect * page.derotation_matrix).height
    body = [b for b in blocks if b[3] > height*.12 and b[1] < height*.88]
    body_chars = sum(sum(not c.isspace() for c in b[4]) for b in body)
    damaged = sum(damaged_character(c) for c in text)
    corrupt = damaged >= 2 and damaged/max(1, len(text)) >= .08
    coverage = image_coverage(page)
    image_dominant = coverage >= .58
    image_only = not text and coverage >= .28
    scan_like = image_dominant and body_chars < 100
    # Invisible text under a full page image may itself be prior OCR.
    hidden_layer = image_dominant and any(entry[0] == "ignore-text" for entry in page.get_bboxlog())
    if corrupt:
        kind = "suspect_native_layer"
    elif scan_like or image_only:
        kind = "scan_or_image_dominant"
    elif hidden_layer:
        kind = "raster_with_hidden_text_layer"
    elif coverage >= .28 and body_chars < 180:
        kind = "possible_mixed_raster_text"
    elif text:
        kind = "native_text"
    elif coverage or page.get_bboxlog():
        kind = "non_text_content"
    else:
        kind = "blank"
    suspect = corrupt or scan_like or image_only or hidden_layer
    candidate = corrupt or scan_like or image_only or kind == "possible_mixed_raster_text"
    return PageEvidence(page.number+1, page.rect.width, page.rect.height, page.rotation, len(text), damaged,
                        round(coverage, 4), body_chars, len(blocks), kind,
                        bool(text) and not suspect and page.rotation == 0, candidate)


def inspect_source(path, options):
    with fitz.open(path) as pdf:
        if pdf.needs_pass or not len(pdf):
            raise ValueError("The PDF is encrypted or has zero pages")
        pages = [inspect_page(page) for page in pdf]
        toc = pdf.get_toc()
        first_text = "\n".join(pdf[i].get_text()[:5000] for i in range(min(3, len(pdf))))
        chapter_starts = sorted({page for _, title, page in toc if page > 1 and CHAPTER.match(title.strip())})
    if options.document_type != "auto":
        profile, reason = options.document_type, "manual_override"
    elif len(chapter_starts) >= 2:
        profile, reason = "book", "multiple_chapter_bookmarks"
    elif (re.search(r"(?im)^\s*abstract\b", first_text)
          and re.search(r"(?im)^\s*(?:keywords?|index terms|doi)\b", first_text)):
        profile, reason = "paper", "abstract_and_publication_markers"
    elif re.search(r"(?im)^\s*(?:technical report|research report)(?:\s+(?:no\.?|number)\b|\s*$)", first_text):
        profile, reason = "report", "explicit_report_marker"
    else:
        profile, reason = "generic", "insufficient_document_type_evidence"
    return pages, chapter_starts, {"requested": options.document_type, "applied": profile, "reason": reason}


def available_ram():
    try:
        import psutil
    except ImportError:
        return None
    available = psutil.virtual_memory().available
    try:
        root = Path("/sys/fs/cgroup")
        limit = (root/"memory.max").read_text().strip()
        if limit != "max":
            available = min(available, max(0, int(limit) - int((root/"memory.current").read_text())))
    except (OSError, ValueError):
        pass
    return available


def available_cuda(device):
    torch = sys.modules.get("torch")
    if torch is not None and device in {"auto", "cuda"} and torch.cuda.is_available():
        try:
            return torch.cuda.mem_get_info()[0]
        except RuntimeError:
            pass
    return None


def requested_ocr(pages, mode):
    if mode != "auto":
        return mode == "on"
    return any(page.ocr_candidate for page in pages)


def choose_ranges(pages, starts, options, ram, vram=None):
    """Budget retained page rasters and working copies. This is a heuristic.

    Leave model and system headroom. A safety budget also limits very large
    jobs on machines that report ample RAM or cannot report available RAM.
    """
    mib = 1024**2
    weights = [round(page.width*page.height*4*3*(3 + page.image_coverage +
               (1 if options.ocr == "on" or (options.ocr == "auto" and page.ocr_candidate) else 0))
               + page.native_text_chars*64 + page.text_blocks*1024) for page in pages]
    cpu_budget = min(1536*mib, max(64*mib, int(ram*.30))) if ram is not None else 768*mib
    gpu_budget = max(64*mib, int(vram*.50)) if vram is not None else None
    budget = min(cpu_budget, gpu_budget) if gpu_budget is not None else cpu_budget
    limit = options.chunk_pages or len(pages)
    total = sum(weights)
    meta = {"requested": options.chunk, "page_cap": options.chunk_pages,
            "estimated_full_working_bytes": total, "heuristic_budget_bytes": budget,
            "available_ram_bytes": ram, "available_cuda_bytes_if_initialized": vram,
            "estimate_method": "page_pixels_at_scale_2_working_copies_plus_text_and_raster_density"}
    if options.chunk == "off" or (options.chunk == "auto" and len(pages) <= limit and total <= budget):
        meta["reason"] = "manual_whole_document" if options.chunk == "off" else "within_estimated_budget"
        return [(1, len(pages))], meta
    meta["reason"] = "manual_chunk_mode" if options.chunk == "on" else "estimated_budget_or_page_cap"
    if options.chunk == "on" and len(pages) > 1 and limit >= len(pages) and total <= budget:
        limit = (len(pages)+1)//2
    ranges = []
    start = 1
    while start <= len(pages):
        end, used = start-1, 0
        while end < min(len(pages), start+limit-1) and (end < start or used + weights[end] <= budget):
            used += weights[end]
            end += 1
        if end < len(pages):
            boundaries = [page-1 for page in starts if start <= page-1 <= end and page-1 >= (start+end)//2]
            if boundaries:
                end = boundaries[-1]
        ranges.append((start, end))
        start = end+1
    return ranges, meta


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

    def parse(self, pdf_path, ocr_needed, page_range=None):
        self.last_timings = {}
        start = time.perf_counter()
        import torch
        from docling.datamodel.accelerator_options import AcceleratorOptions
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode
        from docling.document_converter import DocumentConverter, PdfFormatOption
        self.last_timings['runtime_import_seconds'] = time.perf_counter() - start
        start = time.perf_counter()
        reused = ocr_needed in self.converters
        if not reused:
            torch.set_num_threads(self.threads)
            options = PdfPipelineOptions()
            options.do_ocr = ocr_needed
            if ocr_needed and hasattr(options.ocr_options, "replace_broken_text_layer"):
                options.ocr_options.replace_broken_text_layer = True
            if hasattr(options, "enable_remote_services"):
                options.enable_remote_services = False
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
        convert = self.converters[ocr_needed].convert
        if page_range is None:
            result = convert(Path(pdf_path), raises_on_error=False)
        else:
            import inspect
            if "page_range" not in inspect.signature(convert).parameters:
                raise RuntimeError("Installed Docling lacks public convert(page_range=...)")
            result = convert(Path(pdf_path), page_range=page_range, raises_on_error=False)
        self.last_timings['conversion_seconds'] = time.perf_counter() - start
        status = str(result.status).lower()
        messages = [str(item.error_message)[:400] for item in result.errors[:8]]
        if messages:
            self.last_timings["docling_messages"] = messages
        if status.rsplit(".", 1)[-1] != "success":
            detail = " | ".join(messages)
            raise RuntimeError(f"PDF conversion was incomplete ({result.status}): {detail}")
        for doc_item, _ in iter_items(result.document):
            label_val = getattr(doc_item, 'label', None)
            label_str = str(getattr(label_val, 'value', label_val or '')).lower()
            if label_str == 'formula' and not latex_body(getattr(doc_item, 'text', '')):
                raise RuntimeError('Formula transcription is empty')
        return result.document

    def load_document(self, path):
        from docling_core.types.doc import DoclingDocument
        return DoclingDocument.load_from_json(path)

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


class Exporter:
    def __init__(self, pdf_path, out, settings, pdf, facts, sections, source_hash):
        self.pdf_path, self.out = Path(pdf_path), Path(out)
        self.pdf, self.facts, self.sections = pdf, facts, sections
        self.settings, self.source_hash = settings, source_hash
        self.counter, self.citation_counts = Counter(), Counter()
        self.timings = {}
        self.items, self.warnings, self.removed = [], [], []
        self.asset_warnings, self.boundary_warnings = [], []
        self.item_matches = Counter()
        self.pending_prose = ""
        self.pending_location = None
        self.deferred_assets = []
        self.scope, self.section = "document", None
        self.section_map = {section["item_id"]: section for section in sections.sections}
        self.semantic_chars, self.source_assets = Counter(), Counter()
        self.doc, self.namespace = None, None
        # Do not guess whether an arbitrary PDF hyphen marks a compound word.
        self.hyphen_spellings = {}
        spellings = set()
        for page in self.pdf:
            if self.facts[page.index].native_reliable:
                spellings.update(re.findall(r"\b[A-Za-z]{2,}(?:-[A-Za-z]{2,}){1,3}\b", page.get_text()))
        for spelling in sorted(spellings):
            words = spelling.split("-")
            for joins in itertools.product(["", "-"], repeat=len(words)-1):
                variant = words[0]+"".join(join+word for join, word in zip(joins, words[1:]))
                if variant != spelling:
                    self.hyphen_spellings.setdefault(variant, set()).add(spelling)
        self.hyphen_spellings = {variant: next(iter(values)) for variant, values in self.hyphen_spellings.items()
                                 if len(values) == 1}

    def bind(self, doc, namespace):
        self.doc, self.namespace = doc, namespace
        self.linked_caption_refs, self.linked_note_refs, self.extra_notes = set(), set(), {}
        assets = [*doc.pictures, *doc.tables]
        for asset in assets:
            if self.key(asset) in self.sections.removed:
                continue
            self.linked_caption_refs.update(r.cref for r in asset.captions)
            self.linked_note_refs.update(r.cref for r in asset.footnotes)
        notes_by_page = {}
        for text in doc.texts:
            if text.prov and text.text.lstrip().startswith(("*", "†")) and text.self_ref not in self.linked_note_refs:
                notes_by_page.setdefault(text.prov[0].page_no, []).append(text)
        claims = {}
        for table in doc.tables:
            if not table.prov:
                continue
            prov = table.prov[-1]
            box = fitz.Rect(bbox_top_left(prov, self.pdf))
            for note in notes_by_page.get(prov.page_no, ()):
                note_box = fitz.Rect(bbox_top_left(note.prov[0], self.pdf))
                if -1 <= note_box.y0-box.y1 <= 12 and note_box.x0 >= box.x0-5 and note_box.x1 <= box.x1+5:
                    claims.setdefault(note.self_ref, []).append((table, note))
        for choices in claims.values():
            if len(choices) == 1:
                table, note = choices[0]
                self.extra_notes.setdefault(table.self_ref, []).append(note)
                self.linked_note_refs.add(note.self_ref)
            else:
                self.asset_warnings.append({"item_id": self.key(choices[0][1]), "reason": "ambiguous_table_note"})

    def key(self, item):
        return item_key(item, self.namespace)

    def native_ok(self, item):
        for position in location(item, self.pdf):
            page = position["page"]
            if not self.facts[page-1].native_reliable:
                return False
            box = fitz.Rect(position["bbox"])
            clip = self.pdf[page-1].get_text(clip=box+(-2,-2,2,2))
            chars = [c for c in clip if not c.isspace()]
            if not chars or sum(damaged_character(c) for c in chars)/len(chars) > .06:
                return False
        return bool(item.prov)

    def audit(self, event):
        if self.citation_counts["total"]:
            self.citations.write(",\n")
        json.dump(event, self.citations, ensure_ascii=False)
        self.citation_counts["total"] += 1
        self.citation_counts[event["decision"]] += 1
        self.citation_counts[event["rule"]] += 1

    def clean(self, text, item, kind="prose", **extra):
        positions = location(item, self.pdf)
        context = {"kind": kind, "item_id": self.key(item), "section": self.section,
                   "scope": self.scope, "page": positions[0]["page"] if positions else None,
                   "pages": sorted({position["page"] for position in positions}), **extra}
        return citation_cleanup(text, self.sections.references.get(self.scope, set()), context, self.audit)

    def emit(self, text):
        text = text.strip()
        if text:
            if self.offset:
                self.markdown.write("\n\n")
                self.offset += 2
            start = self.offset
            self.markdown.write(text)
            self.offset += len(text)
            return start
        return None

    def flush_prose(self):
        self.emit(self.pending_prose)
        self.pending_prose = ""
        self.pending_location = None
        for path, caption in self.deferred_assets:
            self.write_asset(path, caption)
        self.deferred_assets.clear()

    def can_continue(self, text, positions):
        if not self.pending_location or not positions or not re.match(r"^[a-z]", text):
            return False
        prev, current = self.pending_location, positions[0]
        a, b = fitz.Rect(prev["bbox"]), fitz.Rect(current["bbox"])
        if current["page"] == prev["page"]+1:
            ah, bh = self.facts[prev["page"]-1].height, self.facts[current["page"]-1].height
            return a.y1 > .62*ah and b.y0 < .38*bh
        if current["page"] != prev["page"]:
            return False
        overlap = min(a.x1, b.x1)-max(a.x0, b.x0)
        if overlap >= .45*min(a.width, b.width):
            return -3 <= b.y0-a.y1 <= max(20, min(a.height,b.height)*.8)
        # A left-to-right lane transition following a strong vertical reset.
        return b.x0 >= a.x1-3 and a.y1-b.y0 >= 50

    def emit_prose(self, text, item):
        if not text:
            return
        positions = location(item, self.pdf)
        if self.pending_prose and self.can_continue(text, positions):
            if self.pending_prose.endswith("-"):
                # Narrow word-boundary repair. Keep hyphens seen elsewhere.
                tail = re.search(r"[A-Za-z]{2,}-$", self.pending_prose)
                head = re.match(r"[a-z]{2,}\b", text)
                if tail and head:
                    merged = tail[0][:-1] + head[0]
                    self.pending_prose = self.pending_prose[:tail.start()] + self.hyphen_spellings.get(merged, merged) + text[head.end():]
                else:
                    self.pending_prose += " " + text
            else:
                self.pending_prose += " " + text
            self.counter["continuation_blocks_joined"] += 1
            if self.pending_location["page"] != positions[0]["page"]:
                self.counter["cross_page_paragraph_joins"] += 1
        else:
            self.flush_prose()
            self.pending_prose = text
        self.pending_location = positions[-1] if positions else None
        if re.search(r'[.!?:;][\)\]"\u201d]*$', text):
            self.flush_prose()

    def write_asset(self, path, caption):
        self.item_matches[path] += 1
        self.asset_offsets[path] = self.emit("[" + path + "]" + ("\n\n" + caption if caption else ""))

    def emit_asset(self, path, caption=""):
        if self.pending_prose:
            self.deferred_assets.append((path, caption))
        else:
            self.write_asset(path, caption)

    def caption(self, item):
        captions = [ref.resolve(self.doc) for ref in item.captions]
        if not captions:
            self.asset_warnings.append({"item_id": self.key(item), "reason": "no_linked_caption"})
        own_pages = {p.page_no for p in item.prov}
        for caption in captions:
            if not any(p.page_no in own_pages for p in caption.prov):
                self.asset_warnings.append({"item_id": self.key(item), "reason": "caption_on_different_or_unknown_page"})
        return " ".join(self.clean(caption.text, caption, "caption", asset_id=self.key(item)) for caption in captions)

    def prose_in_table(self, item):
        """Recover evident side-by-side sentences from a spurious table prediction.

        Require native geometry, prose in both lanes, and absence of common
        table signals. The original Docling object stays in parsed_document.json.
        """
        data = item.data
        if (not 3 <= data.num_rows <= 40 or data.num_cols != 2 or len(item.prov) != 1
            or item.captions or item.footnotes or self.extra_notes.get(item.self_ref)
            or not self.native_ok(item)):
            return None
        p = item.prov[0]
        page = self.pdf[p.page_no-1]
        box = fitz.Rect(bbox_top_left(p, self.pdf))
        if box.width < page.rect.width*.68:
            return None
        grid, _ = table_grid(item, self.pdf, native_ok=False)
        def sentences(value):
            return [line for line in re.findall(r"[^.!?]+[.!?]", value)
                    if len(re.findall(r"\b[A-Za-z]{2,}\b", line)) >= 5]
        if not all(len(sentences(" ".join(row[column] for row in grid))) >= 3 for column in (0, 1)):
            return None
        if any(cell.col_span != 1 or cell.row_span != 1 or cell.bbox is None for cell in data.table_cells):
            return None
        left = [cell.bbox for cell in data.table_cells if cell.start_col_offset_idx == 0]
        right = [cell.bbox for cell in data.table_cells if cell.start_col_offset_idx == 1]
        if not left or not right:
            return None
        left_end, right_start = max(cell.r for cell in left), min(cell.l for cell in right)
        if right_start-left_end < 7:
            return None
        for drawing in page.get_drawings():
            rect = fitz.Rect(drawing["rect"])
            if (box.x0-5 <= rect.x0 <= rect.x1 <= box.x1+5 and box.y0-5 <= rect.y0 <= rect.y1 <= box.y1+5
                and (rect.width > box.width*.65 or rect.height > box.height*.65)):
                return None
        # A caption close enough to have been missed by Docling is also evidence for preserving a table.
        for text in self.doc.texts:
            if not text.prov or text.prov[0].page_no != p.page_no or not re.match(r"^(?:table|tab\.)\s+\d", text.text, re.I):
                continue
            caption_box = fitz.Rect(bbox_top_left(text.prov[0], self.pdf))
            if (min(box.x1, caption_box.x1) > max(box.x0, caption_box.x0)
                and (abs(box.y1-caption_box.y0) < 32 or abs(box.y0-caption_box.y1) < 32)):
                return None
        divider = (left_end+right_start)/2
        lanes = []
        for column, (x0, x1) in enumerate(((box.x0-3, divider), (divider, box.x1+3))):
            native = page.get_text("blocks", clip=fitz.Rect(x0, box.y0-3, x1, box.y1+3), sort=True)
            paragraphs = [flat(block[4]) for block in native if block[6] == 0 and flat(block[4])]
            model_text = " ".join(row[column] for row in grid)
            native_text = " ".join(paragraphs)
            # A model may split one wrapped sentence across table rows. Use the
            # native paragraphs only after both lanes agree on all non-space text.
            if (re.sub(r"\s+", "", model_text) != re.sub(r"\s+", "", native_text)
                or not sentences(paragraphs[0] if paragraphs else "")):
                return None
            lanes.append(paragraphs)
        return lanes

    def table(self, item):
        recovered = self.prose_in_table(item)
        if recovered:
            self.flush_prose()
            self.counter["table_predictions_recovered_as_prose"] += 1
            self.asset_warnings.append({"item_id": self.key(item), "reason": "prose_lanes_recovered_from_table_prediction",
                                        "locations": location(item, self.pdf)})
            for column, paragraphs in enumerate(recovered, start=1):
                for paragraph in paragraphs:
                    self.emit(self.clean(paragraph, item, "recovered_prose", column=column))
            return
        self.counter["tables"] += 1
        number = self.counter["tables"]
        relative = f"tables/table_{number:03d}.txt"
        caption = self.caption(item)
        grid, split_rows = table_grid(item, self.pdf, self.native_ok(item))
        if not grid or not grid[0]:
            self.asset_warnings.append({"item_id": self.key(item), "reason": "empty_table_grid"})
            grid = [[""]]
        cleaned = [[self.clean(value, item, "table_cell", row=r+1, column=c+1)
                    for c, value in enumerate(row)] for r, row in enumerate(grid)]
        headers, rows = cleaned[0], cleaned[1:]
        notes = " ".join(self.clean(note.text, note, "table_note", asset_id=self.key(item))
                         for note in [*(r.resolve(self.doc) for r in item.footnotes),
                                      *self.extra_notes.get(item.self_ref, [])])
        stream = io.StringIO(newline="")
        if caption:
            stream.write(caption + "\n\n")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)
        if notes:
            stream.write("\nNotes: " + notes + "\n")
        (self.out/relative).write_text(stream.getvalue(), encoding="utf-8")
        self.emit_asset(relative)
        self.items.append({"kind": "table", "item_id": self.key(item), "path": relative, "caption": caption,
                           "rows": len(rows), "columns": len(headers), "notes": notes,
                           "native_baseline_rows_restored": split_rows,
                           "locations": location(item, self.pdf), "review_required": True})

    def picture(self, item):
        self.counter["figures"] += 1
        relative = f"figures/fig_{self.counter['figures']:03d}.png"
        crop_locations = []
        # Model picture boxes can clip axis labels. Prefer full embedded panels
        # located above the linked caption, including PDF-rendered panel labels.
        if (len(item.prov) == 1 and item.captions
                and self.facts[item.prov[0].page_no-1].rotation == 0
                and self.facts[item.prov[0].page_no-1].image_coverage < .58
                and item.captions[0].resolve(self.doc).prov
                and item.captions[0].resolve(self.doc).prov[0].page_no == item.prov[0].page_no):
            pno = item.prov[0].page_no
            page = self.pdf[pno-1]
            cap_item = item.captions[0].resolve(self.doc)
            cap = fitz.Rect(bbox_top_left(cap_item.prov[0], self.pdf))
            floor = 40.0
            for other in self.doc.pictures:
                if other.self_ref == item.self_ref or not other.captions:
                    continue
                t = other.captions[0].resolve(self.doc)
                if not t.prov or t.prov[0].page_no != pno:
                    continue
                prev = fitz.Rect(bbox_top_left(t.prov[0],self.pdf))
                overlap = min(cap.x1,prev.x1)-max(cap.x0,prev.x0)
                if prev.y1 < cap.y0 and overlap > min(cap.width,prev.width)*.5:
                    floor = max(floor,prev.y1+1)
            panels = []
            model_box = fitz.Rect(bbox_top_left(item.prov[0], self.pdf))
            for info in page.get_image_info():
                box = fitz.Rect(info["bbox"])
                if (box.intersects(model_box) and box.y0 >= floor and box.y1 <= cap.y0
                        and model_box.x0-12 <= (box.x0+box.x1)/2 <= model_box.x1+12):
                    panels.append(box)
            if panels:
                rect = fitz.Rect(panels[0])
                for panel in panels[1:]:
                    rect |= panel
                union = rect | model_box
                rect = fitz.Rect(max(0,union.x0-3),max(floor,union.y0-3),
                                 min(page.rect.width,union.x1+3),cap.y0-2)
                if not rect.is_empty and (rect & model_box).get_area() >= .85*model_box.get_area():
                    page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),clip=rect,alpha=False).save(self.out/relative)
                    crop_locations.append({"page":pno,"bbox":list(rect),"panel_count":len(panels)})
        if not crop_locations:
            image = item.get_image(self.doc)
            if image is not None:
                image.save(self.out/relative, format="PNG")
            elif len(item.prov) == 1:
                p = item.prov[0]
                box = fitz.Rect(bbox_top_left(p, self.pdf)) & self.pdf[p.page_no-1].rect
                if box.is_empty:
                    raise RuntimeError("Picture has no usable crop: " + self.key(item))
                self.pdf[p.page_no-1].get_pixmap(matrix=fitz.Matrix(2,2), clip=box, alpha=False).save(self.out/relative)
                crop_locations.append({"page": p.page_no, "bbox": list(box), "method": "native_render_fallback"})
                self.asset_warnings.append({"item_id": self.key(item), "reason": "figure_pdf_render_fallback"})
            else:
                raise RuntimeError("Detected picture has no image: " + self.key(item))
        caption = self.caption(item)
        notes = " ".join(self.clean(note.text, note, "figure_note", asset_id=self.key(item))
                         for note in (ref.resolve(self.doc) for ref in item.footnotes))
        self.emit_asset(relative, "\n\n".join(part for part in (caption, notes) if part))
        self.items.append({"kind": "figure", "item_id": self.key(item), "path": relative, "caption": caption, "notes": notes,
                           "locations": crop_locations or location(item, self.pdf), "review_required": True})

    def native_equation_number(self, item, native):
        match = re.search(r"\((\d+)\)\s*$", native)
        if not match or len(item.prov) != 1:
            return None
        p = item.prov[0]
        box = fitz.Rect(bbox_top_left(p, self.pdf))
        # Require spatial separation from the formula, not simply a trailing
        # parenthesized integer in a flattened PDF text string.
        words = self.pdf[p.page_no-1].get_text("words", clip=box+(-2,-2,3,2))
        labels = sorted((w for w in words if w[4] == match[0]), key=lambda w: w[0])
        if labels:
            label = labels[-1]
            preceding = [w[2] for w in words if w[2] <= label[0] and w[4] != label[4]]
            if preceding and label[0]-max(preceding) >= max(8, (label[3]-label[1])*.8):
                return match[1]
        return None

    def formula(self, item):
        self.flush_prose()
        tex = latex_body(item.text)
        if not tex:
            raise RuntimeError("Formula transcription is empty")
        raw_model_text = tex
        native = getattr(item, "orig", "") or ""
        native_ok = bool(native) and not any(damaged_character(c) for c in native if not c.isspace()) and self.native_ok(item)
        corrections, agreement = [], None
        if native_ok:
            number = self.native_equation_number(item, native)
            tex, corrections, agreement = reconcile_formula(tex, native, item, self.pdf, number)
            if agreement < .90:
                self.counter["formulas_with_low_native_glyph_agreement"] += 1
                self.warnings.append({"item_id": self.key(item), "reason": "low_native_formula_glyph_agreement"})
        else:
            self.counter["formulas_without_native_reconciliation"] += 1
        if not tex.strip() or tex.count("{") != tex.count("}") or "\ufffd" in tex:
            self.warnings.append({"item_id": self.key(item), "reason": "suspicious_formula_delimiters_or_glyphs"})
        self.counter["formula_glyph_corrections"] += len(corrections)
        self.counter["display_equations"] += 1
        self.emit("$$\n" + tex + "\n$$")
        self.items.append({"kind": "equation", "id": f"eq_{self.counter['display_equations']:03d}",
                           "item_id": self.key(item), "locations": location(item, self.pdf), "review_required": True,
                           "transcription": "local formula recognition model", "exported_latex": tex,
                           "native_reliable_for_reconciliation": bool(native_ok and agreement >= .90),
                           "native_text": native if native_ok else None, "raw_model_latex": raw_model_text,
                           "native_glyph_agreement_before_reconciliation": agreement,
                           "glyph_corrections": corrections})

    def process_item(self, item, level):
        key, label = self.key(item), label_of(item)
        positions = location(item, self.pdf)
        text = item_text(item)
        normalized = flat(text)
        if label in {"table", "picture", "formula"}:
            self.source_assets.update({pos["page"] for pos in positions})
        if label == "table" and positions:
            self.semantic_chars[positions[0]["page"]] += sum(len(cell.text) for cell in item.data.table_cells)
        if text and label not in {"page_header", "page_footer"}:
            for page in {pos["page"] for pos in positions}:
                self.semantic_chars[page] += len(normalized)
            if any(damaged_character(char) for char in normalized):
                self.warnings.append({"item_id": key, "page": positions[0]["page"] if positions else None,
                                      "reason": "suspect_extracted_characters"})
        reason = self.sections.removed.get(key)
        if reason:
            self.flush_prose()
            self.removed.append({"item_id": key, "page": positions[0]["page"] if positions else None,
                                 "reason": reason, "text_preview": normalized[:160]})
            self.counter[reason] += 1
            return
        if item.self_ref in self.linked_caption_refs or item.self_ref in self.linked_note_refs:
            return

        profile = self.settings["document_profile"]["applied"]
        section = self.section_map.get(key)
        if section:
            self.section, self.scope = section["text"], section["scope"]
        page = positions[0]["page"] if positions else None
        margin = self.sections.margin_label(item, positions, self.facts)
        marker = self.sections.margin_keys.get(margin, set()) if margin else ()
        if (label in {"page_header", "page_footer"} and len(marker) >= 2
            or margin and normalized.isdecimal() and len(normalized) <= 7 and self.matches_page_number(page, int(normalized), marker)):
            self.counter["headers_footers_or_page_numbers_removed"] += 1
            self.removed.append({"item_id": key, "page": page, "reason": "repeated_margin_furniture",
                                 "text_preview": normalized[:160]})
            return
        if (profile == "paper" and page == 1 and label in {"footnote", "page_footer"}
            and re.fullmatch(r"(?:e-?mail\s*:\s*)?[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", normalized, re.I)):
            self.counter["author_contacts_removed"] += 1
            self.removed.append({"item_id": key, "page": page, "reason": "standalone_author_email"})
            return
        if label == "picture":
            self.picture(item)
        elif label == "table":
            self.table(item)
        elif label == "formula":
            self.formula(item)
        elif section or label in {"title", "section_header"}:
            self.flush_prose()
            depth = (section or {}).get("depth", heading_depth(item, level))
            heading = "#" * (1 if label == "title" else depth+1)
            if len(normalized) < 100 and re.match(r"^[A-Za-z][\w() -]{0,16}\s*=", normalized):
                self.warnings.append({"item_id": key, "page": page, "reason": "possible_equation_labeled_as_heading"})
            self.emit(heading + " " + self.clean(text, item, "heading"))
        elif label in {"footnote", "caption", "page_header", "page_footer"} and text:
            self.flush_prose()
            self.emit(self.clean(text, item, label))
            if label == "footnote":
                self.counter["technical_or_unclassified_footnotes_preserved"] += 1
            elif label == "caption":
                self.asset_warnings.append({"item_id": key, "page": page, "reason": "unlinked_caption_preserved"})
        elif text:
            if self.native_ok(item):
                enriched, recovered = inline_math_from_pdf(item, self.pdf, text)
                self.counter["inline_math_replacements"] += recovered
            else:
                enriched = text
                self.counter["prose_blocks_without_native_reconstruction"] += 1
            special = re.match(r"^(Abstract|Index Terms)\s*[-—–:]\s*(.*)$", enriched, re.S|re.I)
            if special:
                self.flush_prose()
                self.emit("## " + special[1])
                enriched = special[2]
            cleaned = self.clean(enriched, item, "list_item" if label == "list_item" else "prose")
            if label == "list_item":
                self.flush_prose()
                if cleaned and not REFERENCE_ENTRY.match(cleaned) and not cleaned.startswith(("- ", "* ", "• ")):
                    cleaned = "- " + cleaned
                self.emit(cleaned)
            else:
                self.emit_prose(cleaned, item)
            self.counter["text_blocks"] += 1

    def matches_page_number(self, page, number, marker):
        return bool(page and (page, number) in marker and
                    ((page-1, number-1) in marker or (page+1, number+1) in marker))

    def check_boundary(self, left, right, page):
        """Review seams without joining distinct tables, equations or captions."""
        seam_labels = {"formula", "picture", "table", "caption", "footnote", "text"}
        left_items = [entry for entry in left if entry["label"] in seam_labels]
        right_items = [entry for entry in right if entry["label"] in seam_labels]
        left_assets = [entry for entry in left_items if entry["label"] != "text"]
        right_assets = [entry for entry in right_items if entry["label"] != "text"]
        left_prose = [entry for entry in left_items if entry["label"] == "text" and entry["text"]]
        right_prose = [entry for entry in right_items if entry["label"] == "text" and entry["text"]]
        reasons = []
        if left_assets or right_assets:
            reasons.append("cross_range_asset_formula_caption_or_note_requires_review")
        if left_prose and right_prose:
            before, after = left_prose[-1], right_prose[0]
            if before["text"] == after["text"]:
                reasons.append("identical_text_at_adjacent_range_edges")
            if not re.search(r"[.!?:;][\)\]\"\u201d]*$", before["text"]):
                reasons.append("possible_cross_range_paragraph_transition")
        if reasons:
            self.boundary_warnings.append({"between_pages": [page-1, page], "reasons": reasons,
                                           "left_items": [row["id"] for row in left_items[-5:]],
                                           "right_items": [row["id"] for row in right_items[:5]]})

    def run(self, checkpoints, loader):
        processing_start = time.perf_counter()
        for name in ("figures", "tables"):
            (self.out/name).mkdir(parents=True, exist_ok=True)
        self.offset, self.asset_offsets = 0, {}
        with (self.out/"intermediate.md").open("w", encoding="utf-8", newline="\n") as self.markdown, \
             (self.out/"citation_removal_log.json").open("w", encoding="utf-8", newline="\n") as self.citations:
            self.citations.write('{"schema_version":1,"events":[\n')
            for index, checkpoint in enumerate(checkpoints):
                doc = loader(checkpoint["path"])
                self.bind(doc, checkpoint["namespace"])
                left, right = [], []
                for item, level in iter_items(doc):
                    label, key = label_of(item), self.key(item)
                    for p in getattr(item, "prov", ()):
                        if p.page_no in (checkpoint["start"], checkpoint["end"]):
                            row = {"id": key, "label": label, "text": flat(getattr(item, "text", ""))}
                            if p.page_no == checkpoint["start"] and len(right) < 12:
                                right.append(row)
                            if p.page_no == checkpoint["end"]:
                                left = [*left[-11:], row]
                    self.process_item(item, level)
                if index:
                    self.check_boundary(previous_left, right, checkpoint["start"])
                previous_left = left
                self.doc = doc = None
            self.flush_prose()
            if self.offset:
                self.markdown.write("\n")
            self.citations.write('\n],"summary":')
            json.dump(dict(self.citation_counts), self.citations)
            self.citations.write("}\n")
        self.timings["postprocessing_body_seconds"] = time.perf_counter() - processing_start
        export_start = time.perf_counter()
        report = self.validate()
        manifest = {"schema_version": 2, "script_version": VERSION,
                    "source_pdf": self.pdf_path.name, "source_pdf_sha256": self.source_hash,
                    "pdf_pages": len(self.pdf), "document_inputs": ["local_pdf"], "settings": self.settings,
                    "package_versions": environment_versions(),
                    "reading_order": "Docling reading order within each processed range",
                    "reference_numbers_found": sorted({n for b in self.sections.bibliographies for n in b["numbers"]}),
                    "reference_numbers_by_scope": {k: sorted(v) for k, v in self.sections.references.items()},
                    "bibliographies": self.sections.bibliographies, "sections": self.sections.sections,
                    "items": self.items}
        write_json(self.out/"manifest.json", manifest)
        write_json(self.out/"quality_report.json", report)
        self.timings["export_validation_seconds"] = time.perf_counter() - export_start
        return report

    def validate(self):
        errors = []
        expected = {item["path"]: item for item in self.items if "path" in item}
        placeholder = re.compile(r"\[(?:tables/table_\d+\.txt|figures/fig_\d+\.png)\]")
        actual = Counter()
        with (self.out/"intermediate.md").open(encoding="utf-8") as markdown:
            for line in markdown:
                actual.update(match[0][1:-1] for match in placeholder.finditer(line))
        for path in sorted(set(expected) | set(actual)):
            file = self.out/path
            if path not in expected or actual[path] != 1 or self.item_matches[path] != 1:
                errors.append("Incorrect or unexpected placeholder " + path)
            if not file.is_file() or not file.stat().st_size:
                errors.append("Missing/empty asset " + path)
            elif path in expected:
                expected[path]["sha256"] = digest(file)
                expected[path]["placeholder_char_offset"] = self.asset_offsets.get(path)
        pages = []
        for fact in self.facts:
            chars = self.semantic_chars[fact.page]
            flags = []
            if fact.ocr_candidate and self.settings["ocr_mode"] == "off":
                flags.append("ocr_candidate_with_ocr_off")
            if fact.ocr_candidate and not chars:
                flags.append("potential_missing_text_on_raster_or_corrupt_page")
            elif fact.ocr_candidate and fact.image_coverage >= .58 and chars < 40:
                flags.append("very_little_semantic_text_on_image_dominant_page")
            if fact.classification == "non_text_content" and not (chars or self.source_assets[fact.page]):
                flags.append("visible_content_without_extracted_items")
            if fact.native_text_chars >= 80 and chars < .45*fact.native_text_chars:
                flags.append("low_extracted_text_relative_to_native_layer")
            if fact.damaged_chars:
                flags.append("suspect_native_glyphs")
            if fact.classification == "raster_with_hidden_text_layer":
                flags.append("prior_hidden_text_layer_may_be_ocr")
            if fact.rotation:
                flags.append("rotated_page_native_reconstruction_bypassed")
            pages.append({**asdict(fact), "structured_semantic_chars": chars,
                          "structured_asset_items": self.source_assets[fact.page], "flags": flags})
        review_reasons = []
        if any(r["ocr_enabled"] for r in self.settings["chunk"]["ranges"]):
            review_reasons.append("ocr_pipeline_enabled_review_transcription")
        if any(p["flags"] for p in pages):
            review_reasons.append("page_integrity_signals")
        if self.sections.warnings or self.sections.suspect_order:
            review_reasons.append("section_or_reading_order_signals")
        if self.warnings or self.items or self.asset_warnings or self.counter["inline_math_replacements"]:
            review_reasons.append("verify_math_and_assets_against_pdf")
        if len(self.settings["chunk"]["ranges"]) > 1:
            review_reasons.append("range_boundaries_require_review")
        if self.citation_counts["removed"]:
            review_reasons.append("review_removed_citations")
        status = "failed" if errors else ("review_required" if review_reasons else "accepted")
        return {"status": status, "execution_checks_passed": not errors, "scientific_accuracy_verified": False,
                "statistics": {**dict(self.counter), "numeric_citation_groups_removed": self.citation_counts["removed"],
                               "numeric_bracket_groups_retained": self.citation_counts["retained"]},
                "errors": errors, "warnings": self.warnings, "review_reasons": review_reasons,
                "manual_review_required": status == "review_required", "document_profile": self.settings["document_profile"],
                "pages_total": len(self.facts), "pages_processed": [page.page for page in self.facts],
                "pages_skipped": [], "pages_failed": [], "pages": pages, "ocr_mode": self.settings["ocr_mode"],
                "ocr_enabled": any(r["ocr_enabled"] for r in self.settings["chunk"]["ranges"]),
                "ocr_regions_observable": False, "section_removals": self.removed,
                "bibliographies": self.sections.bibliographies, "section_warnings": self.sections.warnings,
                "appendices": [s for s in self.sections.sections if s["appendix"]],
                "reading_order_warnings": self.sections.suspect_order, "asset_warnings": self.asset_warnings,
                "chunk": self.settings["chunk"], "chunk_boundary_warnings": self.boundary_warnings,
                "html_used": False, "gpt_api_used": False}


def iter_items(doc):
    import inspect
    from docling_core.types.doc import ContentLayer
    parameters = inspect.signature(doc.iterate_items).parameters
    kwargs = {"traverse_pictures": True} if "traverse_pictures" in parameters else {}
    if "included_content_layers" not in parameters:
        yield from doc.iterate_items(**kwargs)
        return
    body_layers = {ContentLayer.BODY}
    if hasattr(ContentLayer, "NOTES"):
        body_layers.add(ContentLayer.NOTES)
    # Unusual or technical notes can be labeled as furniture. Retain them
    # after the body of their source page; filter only corroborated repeats.
    furniture = []
    for item, level in doc.iterate_items(included_content_layers={ContentLayer.FURNITURE}, **kwargs):
        prov = getattr(item, "prov", ())
        furniture.append((prov[0].page_no if prov else float("inf"), item, level))
    furniture.sort(key=lambda row: row[0])
    previous = 0
    for item, level in doc.iterate_items(included_content_layers=body_layers, **kwargs):
        prov = getattr(item, "prov", ())
        page = prov[0].page_no if prov else 0
        while previous < len(furniture) and furniture[previous][0] < page:
            _, node, depth = furniture[previous]
            yield node, depth
            previous += 1
        yield item, level
    for _, item, level in furniture[previous:]:
        yield item, level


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
    for name in ['docling', 'docling-slim', 'docling-core', 'docling-ibm-models', 'docling-parse',
                 'torch', 'torchvision', 'transformers', 'PyMuPDF', 'pylatexenc', 'onnxruntime', 'rapidocr', 'psutil']:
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
        required = {'intermediate.md', 'parsed_document.json', 'manifest.json', 'quality_report.json', 'citation_removal_log.json'}
        if not required.issubset(expected) or not (directory/'figures').is_dir() or not (directory/'tables').is_dir():
            return False
        if inventory(directory) != expected:
            return False
        report = json.loads((directory/'quality_report.json').read_text(encoding='utf-8'))
        return report.get('errors') == [] and report.get('status') in {'accepted', 'review_required'}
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


def verify_page_range(doc, start, end):
    expected = set(range(start, end+1))
    reported = {int(page) for page in doc.pages}
    if reported != expected:
        raise RuntimeError(f"Docling page coverage mismatch for {start}–{end}: "
                           f"missing={sorted(expected-reported)}, unexpected={sorted(reported-expected)}")
    for item, _ in iter_items(doc):
        if any(p.page_no not in expected for p in getattr(item, "prov", ())):
            raise RuntimeError(f"Out-of-range provenance for {item.self_ref} in {start}–{end}")


def oom_error(exc):
    return isinstance(exc, MemoryError) or bool(re.search(
        r"out of (?:memory|host memory)|can't allocate memory|cannot allocate memory|"
        r"cublas_status_alloc_failed|std::bad_alloc|bad allocation|resource exhausted", str(exc), re.I))


def range_checkpoints(source, checkpoint_dir, state_path, state, pdf, pages, session, options, record):
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    index = 0
    while index < len(state["plan"]):
        start, end = state["plan"][index]
        name = f"pages_{start:06d}_{end:06d}"
        path = checkpoint_dir/(name + ".json")
        temp = checkpoint_dir/(name + ".writing")
        existing = state["checkpoints"].get(name)
        ocr = requested_ocr(pages[start-1:end], options.ocr)
        if (existing and existing["ocr_enabled"] == ocr and path.is_file()
            and existing["bytes"] == path.stat().st_size and existing["sha256"] == digest(path)):
            record["ranges_reused"] += 1
            index += 1
            continue
        record["active_range"] = [start, end]
        page_range = None if (start, end) == (1, len(pdf)) else (start, end)
        document, retry = None, None
        phase = time.perf_counter()
        try:
            document = session.parse(source, ocr, page_range)
            verify_page_range(document, start, end)
            document.save_as_json(temp)
            with temp.open("rb+") as written:
                os.fsync(written.fileno())
            temp.replace(path)
        except Exception as exc:
            if options.chunk == "off" or start == end or not oom_error(exc):
                raise
            retry = f"{type(exc).__name__}: {str(exc)[:300]}"
        finally:
            document = None
            temp.unlink(missing_ok=True)
        if retry:
            session.close()
            middle = (start+end)//2
            children = [[start, middle], [middle+1, end]]
            state["retries"].append({"range": [start, end], "new_ranges": children, "reason": retry})
            state["plan"][index:index+1] = children
            state["checkpoints"].pop(name, None)
            atomic_json(state_path, state)
            continue
        checkpoint_seconds = time.perf_counter() - phase - sum(
            session.last_timings.get(field, 0) for field in
            ("runtime_import_seconds", "model_initialization_seconds", "conversion_seconds"))
        state["checkpoints"][name] = {"start": start, "end": end, "ocr_enabled": ocr,
                                     "ocr_reason": ("manual_" + options.ocr if options.ocr != "auto"
                                                    else "page_evidence" if ocr else "no_ocr_candidate_in_range"),
                                     "ocr_candidate_pages": [p.page for p in pages[start-1:end] if p.ocr_candidate],
                                     "bytes": path.stat().st_size, "sha256": digest(path),
                                     "timings": {**session.last_timings, "checkpoint_export_seconds": max(0, checkpoint_seconds)}}
        atomic_json(state_path, state)
        for field in ("model_initialization_seconds", "runtime_import_seconds", "conversion_seconds"):
            record[field] = record.get(field, 0) + session.last_timings.get(field, 0)
        record["checkpoint_export_seconds"] = record.get("checkpoint_export_seconds", 0) + max(0, checkpoint_seconds)
        record["converter_reuses"] += bool(session.last_timings.get("converter_reused"))
        index += 1
    record.pop("active_range", None)
    record["retries"] = state["retries"]
    checkpoints = []
    partial = len(state["plan"]) > 1
    for start, end in state["plan"]:
        name = f"pages_{start:06d}_{end:06d}"
        checkpoints.append({**state["checkpoints"][name], "path": checkpoint_dir/(name+".json"),
                            "namespace": name if partial else None})
    return checkpoints


def write_parsed_document(output, checkpoints, name):
    import shutil
    if len(checkpoints) == 1:
        shutil.copyfile(checkpoints[0]["path"], output)
        return
    with output.open("wb") as stream:
        header = {"schema_name": "PdfPreprocessRangeDocument", "schema_version": 1, "source_pdf": name}
        stream.write(json.dumps(header, ensure_ascii=False).encode("utf-8")[:-1] + b',"ranges":[\n')
        for i, checkpoint in enumerate(checkpoints):
            if i:
                stream.write(b",\n")
            meta = {k: checkpoint[k] for k in ("start", "end", "namespace")}
            stream.write(json.dumps(meta).encode("utf-8")[:-1] + b',"document":')
            with checkpoint["path"].open("rb") as source:
                shutil.copyfileobj(source, stream, length=1024*1024)
            stream.write(b"}")
        stream.write(b"\n]}\n")


def discard_checkpoint_directory(path):
    import shutil
    try:
        if path.is_dir():
            shutil.rmtree(path)
    except OSError:
        logging.warning("Could not clean completed checkpoint directory: %s", path, exc_info=True)


def process_one(pdf_path, out, session, cache_pages=2, cache_mb=64, options=None):
    """Publish only complete documents. Keep verified Docling ranges on interruption."""
    import shutil
    options = options or ProcessingOptions()
    pdf_path, out = Path(pdf_path).resolve(), Path(out).resolve()
    started = time.perf_counter()
    record = {'source_pdf': str(pdf_path), 'output': str(out), 'status': 'failed', 'pdf_pages': None,
              'ranges_reused': 0, 'converter_reuses': 0}
    session.last_timings = {}
    monitor = ResourceMonitor().start()
    state = None
    try:
        key = hashlib.sha256(str(out).encode()).hexdigest()[:24]
        state_path = out.parent/'.pdf_v3_state'/(key + '.json')
        stage = out.with_name('.' + out.name + '.v3-partial')
        checkpoint_dir = out.parent/'.pdf_v3_state'/(key + '.ranges')
        # Share the V2 advisory lock for a user-specified identical destination.
        with OutputLock(out.parent/'.pdf_v2_state'/(key + '.lock')):
            if out.is_file() or stage.is_symlink() or checkpoint_dir.is_symlink():
                raise RuntimeError("Output, staging or checkpoint path is not a safe directory")
            fingerprint = {'source_pdf_sha256': digest(pdf_path), 'source_pdf_name': pdf_path.name,
                           'script_sha256': digest(Path(__file__)), 'packages': environment_versions(),
                           'device': session.device, 'threads': session.threads, 'processing': asdict(options)}
            if state_path.exists():
                state = json.loads(state_path.read_text(encoding='utf-8'))
                if state.get('output') != str(out) or state.get('stage') != str(stage):
                    raise RuntimeError('Output state ownership mismatch')
            matches = bool(state and state.get('fingerprint') == fingerprint)
            if out.exists() and any(out.iterdir()):
                if not (matches and state.get('status') in {'success', 'ready'}
                        and inventory_matches(out, state.get('artifacts', {}))):
                    raise RuntimeError('Output exists but is unowned, changed, or incomplete; use a new --out directory: ' + str(out))
                state['status'] = 'success'
                atomic_json(state_path, state)
                record.update(status='skipped_success', pdf_pages=state['pdf_pages'], quality_status=state['quality_status'])
                discard_checkpoint_directory(checkpoint_dir)
                return record
            if matches and state.get('status') == 'ready' and stage.is_dir() and inventory_matches(stage, state['artifacts']):
                record.update(status='success', pdf_pages=state['pdf_pages'], quality_status=state['quality_status'],
                              recovered_ready_stage=True)
            else:
                if (stage.exists() or checkpoint_dir.exists()) and not state:
                    raise RuntimeError('Unowned partial data. Use a new --out directory: ' + str(out))
                phase = time.perf_counter()
                pages, chapter_starts, profile = inspect_source(pdf_path, options)
                record['preflight_seconds'] = time.perf_counter() - phase
                record['pdf_pages'] = len(pages)
                if not matches or not state.get("plan"):
                    ranges, plan = choose_ranges(pages, chapter_starts, options, available_ram(), available_cuda(session.device))
                    if checkpoint_dir.exists():
                        shutil.rmtree(checkpoint_dir)
                    state = {'status': 'in_progress', 'output': str(out), 'stage': str(stage), 'fingerprint': fingerprint,
                             'plan': [list(pair) for pair in ranges], 'plan_metadata': plan, 'checkpoints': {}, 'retries': []}
                state["status"] = "in_progress"
                atomic_json(state_path, state)
                if stage.exists():
                    shutil.rmtree(stage)
                stage.mkdir(parents=True)
                with CachedPDF(pdf_path, cache_pages, cache_mb) as pdf:
                    phase = time.perf_counter()
                    checkpoints = range_checkpoints(pdf_path, checkpoint_dir, state_path, state, pdf,
                                                    pages, session, options, record)
                    record['docling_total_seconds'] = time.perf_counter() - phase
                    phase = time.perf_counter()
                    write_parsed_document(stage/'parsed_document.json', checkpoints, pdf_path.name)
                    parsed_seconds = time.perf_counter() - phase
                    settings = {"device": session.device, "threads": session.threads, "document_profile": profile,
                                "ocr_mode": options.ocr, "ocr_enabled": any(c["ocr_enabled"] for c in checkpoints),
                                "ocr_decision_reason": "manual_" + options.ocr if options.ocr != "auto" else "page_evidence_per_range",
                                "chunk": {**state["plan_metadata"], "reused_ranges": record["ranges_reused"],
                                          "ranges": [{k: value for k, value in c.items() if k != "path"} for c in checkpoints],
                                          "memory_retries": state["retries"]},
                                "html_used": False, "document_remote_api_used": False}
                    sections = SectionIndex(profile["applied"])
                    phase = time.perf_counter()
                    for checkpoint in checkpoints:
                        parsed = session.load_document(checkpoint["path"])
                        verify_page_range(parsed, checkpoint["start"], checkpoint["end"])
                        for item, level in iter_items(parsed):
                            sections.scan(item, level, checkpoint["namespace"], pdf, pages)
                        parsed = None
                    sections.finish()
                    exporter = Exporter(pdf_path, stage, settings, pdf, pages, sections, fingerprint["source_pdf_sha256"])
                    init_seconds = time.perf_counter() - phase
                    report = exporter.run(checkpoints, session.load_document)
                    record['postprocessing_seconds'] = init_seconds + exporter.timings['postprocessing_body_seconds']
                    record['export_validation_seconds'] = parsed_seconds + exporter.timings['export_validation_seconds']
                    record['page_cache'] = dict(pdf.stats)
                if report['errors']:
                    raise RuntimeError('Output validation failed: ' + '; '.join(report['errors']))
                if digest(pdf_path) != fingerprint['source_pdf_sha256']:
                    raise RuntimeError('Source PDF changed during processing')
                record["quality_status"] = report["status"]
                record["document_profile"] = profile
                record["chunk"] = settings["chunk"]
                state.update(status='ready', artifacts=inventory(stage), pdf_pages=record['pdf_pages'],
                             quality_status=record["quality_status"])
                atomic_json(state_path, state)
            phase = time.perf_counter()
            if out.exists():
                out.rmdir()
            stage.rename(out)
            state['status'] = 'success'
            atomic_json(state_path, state)
            record['commit_verification_seconds'] = time.perf_counter() - phase
            record['status'] = 'success'
            discard_checkpoint_directory(checkpoint_dir)
    except Exception as exc:
        record['status'] = 'failed'
        record['error'] = f'{type(exc).__name__}: {exc}'
        record['failure_timings'] = dict(session.last_timings)
        if record.get("active_range"):
            record["uncompleted_range"] = record.pop("active_range")
        logging.exception('PDF failed: %s', pdf_path)
        session.close()
    finally:
        gc.collect()
        record['memory'] = monitor.stop()
        record['total_seconds'] = time.perf_counter() - started
        pages = record.get('pdf_pages')
        record['seconds_per_page'] = record['total_seconds'] / pages if pages else None
    return record


def run_batch(jobs, report_path, device='auto', threads=4, cache_pages=2, cache_mb=64, options=None):
    options = options or ProcessingOptions()
    session = ModelSession(device, threads)
    started = time.perf_counter()
    report = {'script_version': VERSION, 'platform': platform.platform(), 'python': sys.version,
              'packages': environment_versions(), 'device': device, 'threads': threads,
              'cache_pages': cache_pages, 'cache_mb': cache_mb, 'document_concurrency': 1,
              'requested_processing': asdict(options),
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
            record = process_one(source, out, session, cache_pages, cache_mb, options)
            report['documents'].append(record)
            save_report()
            print(json.dumps(record, ensure_ascii=False), flush=True)
    finally:
        session.close()
        save_report()
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description='V3 local PDF preprocessing with reusable Docling models and verified resume.')
    parser.add_argument('pdf', type=Path, help='Local PDF or directory containing PDFs')
    parser.add_argument('--out', type=Path, help='Single PDF: exact output directory; batch: output root')
    parser.add_argument('--device', default='auto', choices=['auto', 'cpu', 'cuda', 'mps'])
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--cache-pages', type=int, default=2)
    parser.add_argument('--cache-mb', type=float, default=64)
    parser.add_argument('--ocr', choices=['auto', 'on', 'off'], default='auto',
                        help='Enable standard region OCR by page evidence, always, or never')
    parser.add_argument('--document-type', choices=['auto', 'paper', 'book', 'report'], default='auto',
                        help='Content profile; independent of OCR and chunk planning')
    parser.add_argument('--chunk', choices=['auto', 'on', 'off'], default='auto',
                        help='Use estimated memory budget, enable range planning, or require full-document conversion')
    parser.add_argument('--chunk-pages', type=int, help='Maximum pages per range in auto/on')
    parser.add_argument('--recursive', action='store_true', help='Include nested PDF directories')
    parser.add_argument('--report', type=Path, help='Performance report path outside per-PDF outputs')
    args = parser.parse_args(argv)
    if args.threads < 1 or args.cache_pages < 0 or not math.isfinite(args.cache_mb) or args.cache_mb < 0:
        parser.error('threads must be positive; cache limits must be finite and nonnegative')
    if args.chunk_pages is not None and args.chunk_pages < 1:
        parser.error('--chunk-pages must be positive')
    if args.chunk == 'off' and args.chunk_pages is not None:
        parser.error('--chunk-pages applies to auto/on only')
    if args.pdf.is_file() and args.pdf.suffix.lower() == '.pdf':
        out = args.out or args.pdf.with_name(args.pdf.stem + '_intermediate_v3')
        jobs = [(args.pdf, out)]
        report_path = args.report or out.with_name(out.name + '_performance.json')
    elif args.pdf.is_dir():
        root = args.out or args.pdf.with_name(args.pdf.name + '_intermediate_v3')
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
    resolved_destinations = {out.resolve() for _, out in jobs}
    for source, out in jobs:
        if any(parent in resolved_destinations for parent in out.resolve().parents):
            parser.error('Per-PDF output directories would be nested')
        if report_path.exists() and report_path.suffix.lower() == '.pdf':
            parser.error('Performance report cannot overwrite a PDF')
        if report_path.resolve() == source.resolve() or report_path.resolve().is_relative_to(out.resolve()):
            parser.error('Performance report must be outside source files and per-PDF output directories')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    options = ProcessingOptions(args.ocr, args.document_type, args.chunk, args.chunk_pages)
    report = run_batch(jobs, report_path, args.device, args.threads, args.cache_pages, args.cache_mb, options)
    print(json.dumps({'performance_report': str(report_path.resolve()), **report['summary']}, ensure_ascii=False, indent=2))
    return 1 if report['summary']['counts'].get('failed') else 0


if __name__ == '__main__':
    raise SystemExit(main())