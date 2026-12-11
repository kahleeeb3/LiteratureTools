"""doi_lookup.py (start-review skill): CSL parsing and the lookup flow, with the network mocked."""
import io
import json
import urllib.error

import pytest

import common
import doi_lookup

CROSSREF_CSL = {
    "type": "article-journal",
    "title": "Social force model for pedestrian dynamics",
    "container-title": "Physical Review E",
    "author": [{"family": "Helbing", "given": "Dirk"}, {"family": "Molnár", "given": "Péter"}],
    "issued": {"date-parts": [[1995, 5, 1]]},
    "DOI": "10.1103/PhysRevE.51.4282",
}

DATACITE_CSL = {
    "type": "dataset",
    "title": "Pedestrian trajectories at a bottleneck",
    "author": [{"literal": "Jülich Supercomputing Centre"}],
    "issued": {"date-parts": [["2016"]]},
    "publisher": "Forschungszentrum Jülich",
}


def test_repo_root_and_shared_normalize_doi():
    root = common.repo_root()
    assert (root / ".claude" / "skills").is_dir()
    assert (root / common.PDF2MD_META).is_file()
    assert common.normalize_doi("https://doi.org/10.1016/J.TRC.2013.02.005") == "10.1016/j.trc.2013.02.005"
    assert common.normalize_doi("doi: 10.3141/2604-14.") == "10.3141/2604-14"


def test_parse_crossref_style():
    rec = doi_lookup.parse_csl(CROSSREF_CSL)
    assert rec == {
        "first_author": "Helbing",
        "authors": ["Helbing", "Molnár"],
        "year": 1995,
        "title": "Social force model for pedestrian dynamics",
        "container": "Physical Review E",
        "type": "article-journal",
    }


def test_parse_datacite_style_literal_author_and_string_year():
    rec = doi_lookup.parse_csl(DATACITE_CSL)
    assert rec["first_author"] == "Jülich Supercomputing Centre"
    assert rec["year"] == 2016
    assert rec["container"] == ""


def test_parse_missing_author_and_year_falls_back():
    assert doi_lookup.parse_csl({"title": "x"})["first_author"] == ""
    assert doi_lookup.parse_csl({"title": "x"})["year"] is None
    csl = {"issued": {"date-parts": [[None]]}, "published-online": {"date-parts": [[2021, 3]]}}
    assert doi_lookup.parse_csl(csl)["year"] == 2021


def test_parse_strips_markup_and_lists():
    csl = {"title": ["Crowd  flow in <i>CO</i><sub>2</sub>\n &amp; smoke"], "container-title": ["Safety Science"]}
    rec = doi_lookup.parse_csl(csl)
    assert rec["title"] == "Crowd flow in CO2 & smoke"
    assert rec["container"] == "Safety Science"


def test_parse_caps_long_author_lists():
    csl = {"author": [{"family": f"A{i}"} for i in range(15)]}
    assert doi_lookup.parse_csl(csl)["authors"] == [f"A{i}" for i in range(10)] + ["et al."]


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def mock_urlopen(monkeypatch, outcome):
    calls = []

    def fake(req, timeout):
        calls.append(req)
        if isinstance(outcome, Exception):
            raise outcome
        return FakeResponse(outcome)

    monkeypatch.setattr(doi_lookup.urllib.request, "urlopen", fake)
    return calls


def test_lookup_ok(monkeypatch):
    calls = mock_urlopen(monkeypatch, json.dumps(CROSSREF_CSL).encode())
    rec = doi_lookup.lookup("https://doi.org/10.1103/PhysRevE.51.4282")
    assert rec["status"] == "ok"
    assert rec["doi"] == "10.1103/physreve.51.4282"
    assert rec["input"] == "https://doi.org/10.1103/PhysRevE.51.4282"
    assert rec["year"] == 1995 and rec["error"] == ""
    req = calls[0]
    assert req.full_url == "https://doi.org/10.1103/physreve.51.4282"
    assert req.get_header("Accept") == doi_lookup.ACCEPT
    assert "@" not in req.get_header("User-agent")


def test_lookup_not_found(monkeypatch):
    mock_urlopen(monkeypatch, urllib.error.HTTPError("u", 404, "Not Found", {}, None))
    rec = doi_lookup.lookup("10.9999/does-not-exist")
    assert rec["status"] == "not-found"
    assert rec["title"] == "" and rec["year"] is None


@pytest.mark.parametrize("exc", [urllib.error.HTTPError("u", 503, "x", {}, None),
                                 urllib.error.URLError("no network"), TimeoutError("timed out")])
def test_lookup_network_errors(monkeypatch, exc):
    mock_urlopen(monkeypatch, exc)
    rec = doi_lookup.lookup("10.1/x")
    assert rec["status"] == "error" and rec["error"]


def test_lookup_non_json_body(monkeypatch):
    mock_urlopen(monkeypatch, b"<html>landing page</html>")
    rec = doi_lookup.lookup("10.1/x")
    assert rec["status"] == "error" and "no CSL metadata" in rec["error"]


def test_lookup_rejects_non_doi_without_network(monkeypatch):
    calls = mock_urlopen(monkeypatch, b"{}")
    rec = doi_lookup.lookup("Social force model")
    assert rec["status"] == "error" and not calls


def test_main_prints_json_in_input_order(monkeypatch, capsys):
    mock_urlopen(monkeypatch, json.dumps(CROSSREF_CSL).encode())
    assert doi_lookup.main(["10.1103/physreve.51.4282", "not-a-doi"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert [r["input"] for r in out] == ["10.1103/physreve.51.4282", "not-a-doi"]
    assert [r["status"] for r in out] == ["ok", "error"]
    assert set(out[0]) == set(doi_lookup.FIELDS)
