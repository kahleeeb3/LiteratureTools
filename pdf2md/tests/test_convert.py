from docling_core.types.doc import (BoundingBox, CoordOrigin, DocItemLabel, DoclingDocument, ProvenanceItem, Size,
                                    TableData)

from pdf2md.convert import table_pictures


def prov(page, l=50, b=100, r=400, t=600):
    box = BoundingBox(l=l, t=t, r=r, b=b, coord_origin=CoordOrigin.BOTTOMLEFT)  # as Docling stores them
    return ProvenanceItem(page_no=page, bbox=box, charspan=(0, 0))


def make_doc():
    doc = DoclingDocument(name="t")
    for p in (1, 2, 3, 4):
        doc.add_page(page_no=p, size=Size(width=600, height=800))
    return doc


def test_picture_with_table_caption_is_a_table():
    doc = make_doc()
    cap = doc.add_text(label=DocItemLabel.CAPTION, text="Table 2 Common characteristics", prov=prov(1))
    pic = doc.add_picture(caption=cap, prov=prov(1))
    assert table_pictures(doc) == [pic]


def test_uncaptioned_picture_on_a_page_with_an_orphan_table_caption():
    doc = make_doc()
    doc.add_text(label=DocItemLabel.CAPTION, text="Table 2 (continued)", prov=prov(2, t=700, b=680))
    pic = doc.add_picture(prov=prov(2))
    assert table_pictures(doc) == [pic]


def test_figures_and_pictures_over_real_tables_are_left_alone():
    doc = make_doc()
    fig = doc.add_text(label=DocItemLabel.CAPTION, text="Figure 3. PRISMA flow", prov=prov(1))
    doc.add_picture(caption=fig, prov=prov(1))  # a figure
    cap = doc.add_text(label=DocItemLabel.CAPTION, text="Table 1. Models", prov=prov(3))
    doc.add_table(data=TableData(num_rows=1, num_cols=1), prov=prov(3))
    doc.add_picture(caption=cap, prov=prov(3, l=60, r=390))  # same region as the table Docling found
    doc.add_picture(prov=prov(3, b=650, t=700))  # a logo on a page whose table was found
    assert table_pictures(doc) == []
