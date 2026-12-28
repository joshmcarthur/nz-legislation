"""Set NZLEG_CORPUS to a folder of XML files to check all of them for lost text."""

import os
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pytest

from nzleg.render import SKIP, clean, parse, picture_name, render

MARKUP = re.compile(r'<a id="[^"]*"></a>|<br>|</?su[bp]>|</?details>|</?summary>|\]\([^)]*\)')


def letters(text):
    return Counter(char for char in text if char.isalnum())


def lost(data):
    """The letters and digits in the XML that are not in the Markdown."""
    root = parse(data)
    page = render(root, [])
    source = Counter()

    def read(element):
        if not isinstance(element.tag, str) or element.tag in SKIP | {"pageref"}:
            return
        if element.tag == "contents":
            for note in element.iter("contents-note"):
                source.update(letters(clean("".join(note.itertext()))))
            return
        text = "".join([element.text or "", *(child.tail or "" for child in element)])
        if not re.fullmatch(r"\s*\d{4}-\d\d-\d\d\s*", text):  # shown as "1 July 2024"
            source.update(letters(clean(text)))
        for child in element:
            read(child)

    read(root)
    return source - letters(MARKUP.sub("", page))


def lost_in_file(path):
    return path.name, dict(lost(path.read_bytes()))


@pytest.mark.skipif("NZLEG_CORPUS" not in os.environ, reason="needs NZLEG_CORPUS")
def test_no_text_is_lost_in_the_corpus():
    files = sorted(Path(os.environ["NZLEG_CORPUS"]).glob(os.environ.get("NZLEG_FILES", "*.xml")))
    assert files
    with ProcessPoolExecutor() as pool:
        bad = [result for result in pool.map(lost_in_file, files, chunksize=20) if result[1]]
    assert not bad, f"{len(bad)} of {len(files)}: {bad[:20]}"


def act(body):
    return parse(
        f"<act id='A1'><cover><title>Test Act 2001</title></cover><body>{body}</body></act>"
    )


def body_of(xml, link=None, image=None):
    page = render(act(xml), [], link=link, image=image)
    return page.split("# Test Act 2001\n\n", 1)[1].strip()


SECTION = """<prov id='S5'><label>5</label><heading>Powers</heading><prov.body>
<subprov><label>1</label><para><text>The Minister may—</text>
<label-para><label>a</label><para><text>pay; or</text>
<label-para><label>i</label><para><text>lend</text></para></label-para></para></label-para>
<label-para deletion-status='repealed'><label>b</label><para><text/></para></label-para>
</para></subprov></prov.body></prov>"""


def test_a_section_keeps_its_nesting_and_marks_repealed_items():
    assert body_of(SECTION) == (
        '<a id="S5"></a>\n\n#### 5 Powers\n\n(1) The Minister may—\n\n'
        "- (a) pay; or\n  - (i) lend\n- (b) *\\[Repealed\\]*"
    )


def test_text_that_looks_like_markdown_stays_text():
    page = body_of(
        "<para><text># not a heading</text></para><para><text>1. not a list</text></para>"
        "<para><text>[<emphasis style='bold'>name </emphasis>] a*b $5/$6</text></para>"
    )
    assert page == "\\# not a heading\n\n1\\. not a list\n\n\\[**name** \\] a\\*b \\$5/\\$6"


def test_a_mixed_fraction_does_not_become_another_number():
    xml = "<para><text>7<fraction><numerator>3</numerator><denominator>10</denominator></fraction></text></para>"
    assert body_of(xml) == "7 3/10"


def test_links_only_go_to_known_places():
    xml = "<para><text><extref href='K'>s 1</extref> and <extref href='U'>s 2</extref></text></para>"
    assert body_of(xml, {"K": "x.md#K"}.get) == "[s 1](x.md#K) and s 2"


def test_an_image_shows_if_we_have_it_and_keeps_its_words_if_not():
    xml = """<para><graphic alt-text='Map [1]' fileref='images/Map(1).svg'/></para>
    <table><tgroup><colspec colname='a'/><tbody><row><entry colname='a'><para><graphic
    fileref='images/x.svg'/></para></entry></row></tbody></tgroup></table>"""
    known = {"images/Map(1).svg": "1-act/map%281%29.jpg", "images/x.svg": "1-act/x.jpg"}
    page = body_of(xml, image=known.get)
    assert page.startswith("![Map \\[1\\]](1-act/map%281%29.jpg)\n")
    assert "| ![Image](1-act/x.jpg) |" in page
    assert "Image: Map" in body_of(xml)


@pytest.mark.parametrize(
    "fileref, name",
    [
        ("images/Form1(a),v2.svg", "form1(a),v2.jpg"),
        ("images/../../x.svg", "x.jpg"),
        ("images/..svg", None),
        ("images/a\nD main.svg", None),
        (None, None),
    ],
)
def test_an_image_name_is_safe_as_a_file_name(fileref, name):
    assert picture_name(fileref) == name


def test_a_table_keeps_columns_when_cells_span_but_drops_spacers():
    xml = """<table><heading>Fees</heading><tgroup><colspec colname='a'/><colspec colname='b'/>
    <colspec colname='space'/><colspec colname='c'/><thead><row><entry namest='a' nameend='b'>Fee</entry><entry colname='c'>Unit</entry></row></thead>
    <tbody><row><entry colname='a'>x|y</entry><entry colname='b'>w</entry><entry colname='c'>z</entry></row></tbody></tgroup></table>"""
    assert body_of(xml) == "**Fees**\n\n| Fee |  | Unit |\n| --- | --- | --- |\n| x\\|y | w | z |"
