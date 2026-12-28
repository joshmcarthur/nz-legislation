"""Turns one version's XML into Markdown.

Every paragraph is one line, so that a git diff shows the paragraph that
changed. No word of the law is dropped: tests/test_render.py checks that.
"""

import json
import posixpath
import re
from datetime import date

from lxml import etree

PARSER = {"resolve_entities": False, "no_network": True, "huge_tree": True}
ATIDLM = "{http://www.arbortext.com/namespace/atidlm}"

# Not the words of the law: generated contents, table descriptions for screen
# readers, and data that the drafting software left behind.
SKIP = {
    "toc",
    "summary",
    "colspec",
    "reprint.index",
    "struckoutwords",
    ATIDLM + "resourcepair",
    ATIDLM + "metadata",
}
SPACE = re.compile(r"\s+")
INVISIBLE = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
SPECIAL = re.compile(r"([\\`*_\[\]<>~|])")
ENTITY = re.compile(r"&(?=#?\w+;)")
# GitHub reads "$...$" as mathematics when the second sign touches a word.
MATHS = re.compile(r"\$[^$\n]*[^\s($]\$")
# An image name becomes a file name, so only plain characters are allowed.
PICTURE = re.compile(r"\w[\w(),.&' -]*", re.ASCII)
BLOCK_START = re.compile(r"^(#{1,6}(?=\s|$)|[-+](?=\s|$)|=+$|\d+(?=[.)](?:\s|$)))")

HEADING_LEVEL = {
    "part": 2,
    "schedule": 2,
    "preamble": 2,
    "explnote": 2,
    "conv": 2,
    "end.reprint-note": 2,
    "reprint.note": 3,
    "subpart": 3,
    "schedule.amendments.group1": 3,
    "form": 3,
    "explnote.part": 3,
    "head1": 3,
    "head2": 4,
    "prov": 4,
    "schedule.amendments.group2": 4,
    "schedule.amendments.group3": 5,
    "head3": 5,
    "head4": 6,
    "head5": 6,
    "head6": 6,
}
CROSSHEADS = {
    "crosshead": 3,
    "ird-crosshead": 3,
    "explnote.crosshead": 3,
    "preamble.headlev2": 4,
    "preamble.headlev3": 5,
    "explnote.subhead1": 4,
    "explnote.subhead2": 0,
    "subprov.crosshead": 0,
    "label-para.crosshead": 0,
    "subheading": 0,
}
# Elements that hold running text. Everything else is a container.
INLINE = {
    "text",
    "heading",
    "eqn-line",
    "sig.para",
    "sig.officer",
    "made.at",
    "made.present",
    "gg",
    "gazette-date",
    "issue-authority",
    "admin-office",
    "authorisation",
    "enactment",
    "commencement",
    "follow-text",
    "term.list",
    "empowering-prov",
    "graphic",
    "graphic-text",
    "cf",
    "reprint.amend",
    "amends-affect",
    "amends-effective",
    "amends-text",
    "history-item",
    "authority",
    "quoted-heading",
    "variable-def",
}
LIST_ITEMS = {"label-para", "item"}
FACTS = {
    "act": ("Assent", "date.assent"),
    "regulation": ("Made", "date.signed"),
}


def real(value):
    """The attribute's value, or None for the ways the XML says "nothing"."""
    return None if value in (None, "", "nulldate") else value


def picture_name(fileref):
    """The file name that an image has here, or None if its name is not safe.

    The XML names an .svg, but the source publishes only JPEGs. Lower case,
    because some names differ only in case and some file systems ignore it."""
    stem = posixpath.basename(fileref or "").rpartition(".")[0]
    return stem.lower() + ".jpg" if PICTURE.fullmatch(stem) else None


def plain(element):
    return clean("".join(element.itertext())).strip() if element is not None else ""


def clean(text):
    return SPACE.sub(" ", INVISIBLE.sub("", text or ""))


def escape(text):
    text = ENTITY.sub("&amp;", SPECIAL.sub(r"\\\1", clean(text)))
    return text


def protect(line):
    """Stops Markdown from reading legal text as a heading, a list or maths."""
    line = BLOCK_START.sub(
        lambda m: m[1] + "\\" if m[1][-1].isdigit() else "\\" + m[1], line, count=1
    )
    return line.replace("$", "\\$") if MATHS.search(line) else line


def wrapped(text, mark):
    inner = text.strip()
    if not inner:
        return text
    lead = text[: len(text) - len(text.lstrip())]
    tail = text[len(text.rstrip()) :]
    return f"{lead}{mark}{inner}{mark}{tail}"


def long_date(iso):
    day = date.fromisoformat(iso)
    return f"{day.day} {day:%B %Y}"


class Renderer:
    def __init__(self, link=None, image=None):
        self.link = link or (lambda target: None)
        self.image = image or (lambda fileref: None)
        self.lines = []  # (is list item, prefix, text)

    # -- running text -----------------------------------------------------

    def inline(self, element, plain_marks=False):
        parts = [escape(element.text)]
        for child in element:
            if isinstance(child.tag, str) and child.tag not in SKIP:
                if child.tag == "fraction" and parts[-1][-1:].isdigit():
                    parts.append(" ")  # 7 3/10, not 73/10
                if child.tag == "term" and child.getprevious() is not None and not parts[-1].strip():
                    parts.append(", ")
                parts.append(self.inline_child(child, plain_marks))
            parts.append(escape(child.tail))
        return "".join(parts)

    def inline_child(self, child, plain_marks):
        tag = child.tag
        if tag in ("emphasis", "def-term", "variable"):
            style = "bold" if tag == "def-term" else child.get("style", "italic")
            mark = {"bold": "**", "italic": "*", "bold-italic": "***"}.get(style)
            if tag == "variable":
                mark = "*"
            text = self.inline(child, plain_marks or bool(mark))
            return text if plain_marks or not mark else wrapped(text, mark)
        if tag == "brk":
            return "<br>"
        if tag in ("subscript", "superscript"):
            name = tag[:3]
            return f"<{name}>{self.inline(child, plain_marks)}</{name}>"
        if tag == "fraction":
            return "/".join(self.inline(part, plain_marks).strip() for part in child)
        if tag == "footnote":
            return f" (footnote: {self.flat(child)})"
        if tag in ("graphic", "graphic.inline"):
            return self.picture(child)
        if tag in ("leader", "field"):
            return " \\_\\_\\_\\_ "
        if tag == "pageref":
            return ""
        if tag in ("amend.in", "quote.in"):
            return f"“{self.inline(child, plain_marks)}”"
        text = self.inline(child, plain_marks) if tag in INLINE_CHILDREN else self.flat(child)
        target = child.get("href") if tag not in ("term",) else None
        if tag == ATIDLM + "link":
            pair = child.find(ATIDLM + "resourcepair")
            target = pair.get(ATIDLM + "targetXmlId") if pair is not None else None
        url = self.link(target) if target else None
        return f"[{text.strip()}]({url})" if url and text.strip() and "](" not in text else text

    def picture(self, element):
        words = escape(element.get("alt-text")).strip()
        more = " ".join(self.flat(part) for part in element)
        url = self.image(element.get("fileref"))
        if url:
            return f"![{words or 'Image'}]({url})" + (f" {more}" if more else "")
        note = f"Image: {words}" if words else "Image"
        return f"*[{note}]*".replace("[", "\\[").replace("]", "\\]") + (f" {more}" if more else "")

    def flat(self, element):
        """Block content on one line, for table cells and footnotes."""
        if not any(isinstance(child.tag, str) and child.tag in BLOCKS for child in element):
            return self.inline(element).strip()
        inner = Renderer(self.link, self.image)
        inner.blocks(element, "", 0)
        return "<br>".join(text for _, _, text in inner.lines if text)

    # -- blocks -----------------------------------------------------------

    def add(self, text, prefix="", item=False):
        text = text.strip()
        if text:
            self.lines.append((item, prefix, text))

    def paragraph(self, text, prefix, depth):
        self.add(protect(text.strip()), prefix + "  " * depth)

    def heading(self, element, prefix, level):
        """The heading line of a Part, section and so on, with its link anchor."""
        label = plain(element.find("label"))
        title = element.find("heading")
        words = self.inline(title).replace("<br>", " ").strip() if title is not None else ""
        name = element.tag.capitalize() if element.tag in ("part", "subpart", "schedule") else ""
        if name and re.fullmatch(r"\d*[A-Z]*", label):
            label = f"{name} {label}".strip()
        text = f"{escape(label)} {words}".strip()
        if not text:
            return
        if element.get("id") and not prefix:
            self.add(f'<a id="{element.get("id")}"></a>', prefix)
        self.add(f"{'#' * level} {SPACE.sub(' ', text)}", prefix)

    def blocks(self, element, prefix, depth):
        if (element.text or "").strip():
            self.paragraph(escape(element.text), prefix, depth)
        for child in element:
            if isinstance(child.tag, str) and child.tag not in SKIP:
                self.block(child, prefix, depth)
            if (child.tail or "").strip():
                self.paragraph(escape(child.tail), prefix, depth)

    def block(self, element, prefix, depth):
        tag = element.tag
        if tag in HEADING_LEVEL:
            self.heading(element, prefix, HEADING_LEVEL[tag])
            self.rest(element, prefix, depth, ("label", "heading"))
            self.repealed(element, prefix, depth)
        elif tag in CROSSHEADS:
            level = CROSSHEADS[tag]
            text = self.inline(element, plain_marks=not level).replace("<br>", " ").strip()
            if level:
                self.add(f"{'#' * level} {text}", prefix)
            else:
                self.add(wrapped(text, "**"), prefix + "  " * depth)
        elif tag == "subprov":
            self.labelled(element, prefix, depth, "")
        elif tag in LIST_ITEMS:
            self.labelled(element, prefix, depth, "- ")
        elif tag == "amend":
            self.blocks(element, prefix + "  " * depth + "> ", 0)
        elif tag == "history":
            self.history(element, prefix)
        elif tag == "table":
            self.table(element, prefix + "  " * depth)
        elif tag == "contents":
            for note in element.iter("contents-note"):
                self.blocks(note, prefix, depth)
        elif tag == "label":
            self.paragraph(self.inline(element), prefix, depth)
        elif tag == "title":
            self.paragraph(wrapped(self.inline(element), "**"), prefix, depth)
        elif tag == "example":
            self.paragraph("**Example**", prefix, depth)
            self.blocks(element, prefix, depth)
        elif tag in ("amends-note", "leg-history"):
            for child in element:
                if isinstance(child.tag, str):
                    if child.tag == "heading":
                        self.paragraph(wrapped(self.inline(child, True), "**"), prefix, depth)
                    else:
                        self.paragraph(self.spaced(child), prefix, depth)
        elif tag in INLINE:
            text = self.spaced(element) if len(element) and tag in SPACED else self.inline(element)
            if tag == "graphic":
                text = self.picture(element)
            if tag == "heading":
                text = wrapped(self.inline(element, True).strip(), "**")
            self.paragraph(text, prefix, depth)
        else:
            self.blocks(element, prefix, depth)

    def spaced(self, element):
        """Joins data fields that the XML puts side by side with no space."""
        parts = [escape(element.text)]
        for child in element:
            if isinstance(child.tag, str) and child.tag not in SKIP:
                parts += [self.inline_child(child, False), escape(child.tail)]
        return " ".join(part.strip() for part in parts if part.strip())

    def rest(self, element, prefix, depth, used):
        """Everything but the first child of each kind in `used`."""
        used = [element.find(tag) for tag in used]
        for child in element:
            if isinstance(child.tag, str) and child.tag not in SKIP and child not in used:
                self.block(child, prefix, depth)

    def repealed(self, element, prefix, depth):
        if element.get("deletion-status") and not any(
            plain(part)
            for part in element
            if isinstance(part.tag, str) and part.tag not in ("label", "heading", "notes")
        ):
            self.paragraph(f"*\\[{element.get('deletion-status').capitalize()}\\]*", prefix, depth)

    def labelled(self, element, prefix, depth, bullet):
        """A subsection or a list item: the label goes on its first line."""
        label = plain(element.find("label"))
        if label and element.tag != "item":
            label = f"({label.strip('() ')})"
        start = len(self.lines)
        self.rest(element, prefix, depth + bool(bullet), ("label",))
        if len(self.lines) == start:
            status = element.get("deletion-status")
            if not label and not status:
                return
            text = f"{escape(label)} *\\[{(status or 'blank').capitalize()}\\]*"
            self.add(bullet + text.strip(), prefix + "  " * depth, item=bool(bullet))
            return
        is_item, first_prefix, text = self.lines[start]
        opening = bullet + escape(label)
        if first_prefix == prefix + "  " * (depth + bool(bullet)) and not is_item and (
            not text.startswith("| ")
        ):
            joined = f"{opening} {text}" if label else f"{opening}{text}"
            self.lines[start] = (bool(bullet), prefix + "  " * depth, joined)
        elif label:
            self.lines.insert(start, (bool(bullet), prefix + "  " * depth, opening))

    def history(self, element, prefix):
        notes = [self.inline(note).strip() for note in element.iter("history-note")]
        if notes:
            self.add("<details><summary>Amendment history</summary>", prefix)
            for note in notes:
                self.add(f"- {note}", prefix, item=True)
            self.add("</details>", prefix)

    def table(self, element, prefix):
        caption = [part for part in element if part.tag in ("label", "title", "heading")]
        words = " ".join(self.inline(part, True).replace("<br>", " ").strip() for part in caption)
        self.add(wrapped(words, "**"), prefix)
        for part in element:
            if isinstance(part.tag, str) and part.tag not in SKIP and part.tag != "tgroup":
                if part not in caption:
                    self.block(part, prefix, 0)
        for group in element.iter("tgroup"):
            columns = [spec.get("colname") for spec in group.findall("colspec")]
            head = [self.row(row, columns) for row in group.iterfind("thead/row")]
            body = [self.row(row, columns) for row in group.iterfind("tbody/row")]
            body += [self.row(row, columns) for row in group.iterfind("tfoot/row")]
            width = max((len(row) for row in head + body), default=0)
            if not width or not any(any(row) for row in head + body):
                continue
            # Markdown allows one heading row, so extra ones join it.
            joined = [
                "<br>".join(filter(None, (row[i] if i < len(row) else "" for row in head)))
                for i in range(width)
            ]
            rows = [joined, *(row + [""] * (width - len(row)) for row in body)]
            # The source uses empty columns as space between the others.
            used = [i for i in range(width) if any(row[i] for row in rows)]
            rows = [[row[i] for i in used] for row in rows]
            rows.insert(1, ["---"] * len(used))
            lines = [f"| {' | '.join(row)} |" for row in rows]
            self.lines.append((False, prefix, ("\n" + prefix).join(lines)))

    def row(self, row, columns):
        cells = []
        for entry in row.iterchildren("entry"):
            start, end = entry.get("namest"), entry.get("nameend")
            name = start or entry.get("colname")
            if name in columns:
                cells += [""] * (columns.index(name) - len(cells))
            text = self.flat(entry)
            cells.append("\\$".join(text.split("$")) if MATHS.search(text) else text)
            if start in columns and end in columns:
                cells += [""] * (columns.index(end) - columns.index(start))
        return cells

    def text(self):
        out, last_item, last_prefix = [], False, ""
        for item, prefix, text in self.lines:
            if out and not (item and last_item):
                shared = prefix if prefix.startswith(last_prefix.rstrip()) else last_prefix
                quote = min(prefix, last_prefix, key=len) if ">" in shared else ""
                out.append(quote[: quote.rfind(">") + 1] if ">" in quote else "")
            out.append(prefix + text)
            last_item, last_prefix = item, prefix
        return "\n".join(out) + "\n"


INLINE_CHILDREN = {
    "citation",
    "extref",
    "intref",
    "leg-title",
    "insertwords",
    "amending-provision",
    "amending-leg",
    "amended-provision",
    "amending-operation",
    "amendment-date",
    "amending-instruction",
    "changeable",
    "ministry",
    "term",
    ATIDLM + "link",
    ATIDLM + "linkcontent",
}
BLOCKS = set(HEADING_LEVEL) | set(CROSSHEADS) | LIST_ITEMS | {
    "para",
    "text",
    "list",
    "subprov",
    "def-para",
    "table",
    "legtable",
    "eqn",
    "amend",
    "example",
    "proviso",
}
SPACED = {"history-item", "amends-effective", "amends-affect", "variable-def", "reprint.amend"}


def parse(data):
    return etree.fromstring(data, etree.XMLParser(**PARSER))


def title_of(root):
    return plain(root.find("cover/title"))


def render(root, facts, links=(), link=None, image=None):
    """`facts` are pairs for the top of the file. `links` are ready Markdown.

    `link` and `image` give the address for an id and for an image, or None."""
    page = Renderer(link, image)
    front = "\n".join(f"{name}: {json.dumps(value, ensure_ascii=False)}" for name, value in facts)
    page.add(f"---\n{front}\n---")
    if root.get("id"):
        page.add(f'<a id="{root.get("id")}"></a>')
    page.add(f"# {page.inline(root.find('cover/title')).strip()}")
    if links:
        page.add(" · ".join(links))
    for child in root:
        if not isinstance(child.tag, str):
            continue
        if child.tag == "cover":
            cover(page, child)
        else:
            page.block(child, "", 0)
    return page.text()


def cover(page, element):
    names = {"title.former": "Former title", "title.alt": "Other title"}
    names |= {"reprint-date": "Version as at", "assent": "Assent", "commencement": "Commencement"}
    for child in element:
        if not isinstance(child.tag, str) or child.tag == "title":
            continue
        if child.tag in names:
            text = page.inline(child).strip()
            if re.fullmatch(r"\d{4}-\d\d-\d\d", text):
                text = long_date(text)
            if text:
                page.add(f"**{names[child.tag]}:** {text}")
        else:
            page.block(child, "", 0)
