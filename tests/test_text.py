from argparse import Namespace

import pytest

from zotkit import config
from zotkit.commands import read

MD = """---
citekey: "duives_2013_state"
doi: "10.1016/j.trc.2013.02.005"
---
# State-of-the-art crowd motion simulation models

<!-- page 1 -->

Page one.

<!-- page 2 -->

Page two.
"""


class FakeZotero:
    def __init__(self, data):
        self.data = data

    def item(self, key):
        return {"data": {"key": key, **self.data}}

    def children(self, key):
        return []


@pytest.fixture
def local(tmp_path, monkeypatch):
    (tmp_path / "duives_2013_state.md").write_text(MD, encoding="utf-8")
    monkeypatch.setattr(config, "FULLTEXT_DIR", tmp_path)

    def use(data):
        monkeypatch.setattr(read, "client", lambda args: FakeZotero(data))
    return use


def run(pages=None):
    read.cmd_text(Namespace(key="JUIRINLG", pages=pages, max_chars=100_000))


def test_text_reads_local_file_by_citation_key(local, capsys):
    local({"citationKey": "duives_2013_state", "DOI": "https://doi.org/10.1016/J.TRC.2013.02.005"})
    run(pages="2")
    out = capsys.readouterr().out
    assert out.startswith("---\ncitekey:") and "Page two." in out and "Page one." not in out


def test_text_refuses_a_file_for_another_paper(local, capsys):
    local({"citationKey": "duives_2013_state", "DOI": "10.1000/other"})
    with pytest.raises(SystemExit):
        run()
    assert "belongs to another paper" in capsys.readouterr().err


def test_text_without_local_file(local, capsys):
    local({"citationKey": "nobody_2020_missing"})
    with pytest.raises(SystemExit):
        run(pages="1")
    assert "nobody_2020_missing.md" in capsys.readouterr().err
