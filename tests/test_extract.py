"""Extraction tests, using the real seeded sample deals as fixtures."""

from pathlib import Path

from app.extract import extract_terms

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def load(name):
    return (SAMPLES / name).read_text(encoding="utf-8")


def test_glow_extraction():
    terms = extract_terms(load("good_glow.txt"))
    assert terms["brand"] == "Glow Skincare"
    assert terms["rate"] == 2400
    assert {"format": "reel", "count": 1} in terms["deliverables"]
    assert {"format": "story", "count": 2} in terms["deliverables"]
    assert terms["timeline"]["days"] == 14
    assert terms["exclusivity"]["present"] is True
    assert terms["exclusivity"]["days"] == 45
    assert terms["exclusivity"]["premium"] is True
    assert terms["usage"]["type"] == "organic"
    assert terms["payment"]["terms"] == "net 30"
    assert terms["payment"]["days"] == 30


def test_fitfuel_extraction():
    terms = extract_terms(load("low_rate_fitfuel.txt"))
    assert terms["brand"] == "FitFuel"
    assert terms["rate"] == 600
    assert {"format": "reel", "count": 1} in terms["deliverables"]
    assert {"format": "video", "count": 1} in terms["deliverables"]
    assert terms["timeline"]["days"] == 10
    assert terms["exclusivity"]["present"] is False
    assert terms["usage"]["type"] == "organic"
    assert terms["payment"]["days"] == 30


def test_novatech_extraction():
    terms = extract_terms(load("bad_terms_novatech.txt"))
    assert terms["brand"] == "NovaTech"
    assert terms["rate"] == 3000
    assert {"format": "reel", "count": 2} in terms["deliverables"]
    assert terms["timeline"]["days"] == 5
    assert terms["exclusivity"]["present"] is True
    assert terms["exclusivity"]["days"] == 180
    assert terms["exclusivity"]["premium"] is False
    assert terms["usage"]["type"] == "paid"
    assert terms["usage"]["uplift"] is False
    assert terms["payment"]["terms"] == "net 60"
    assert terms["payment"]["days"] == 60


def test_empty_text_extracts_nothing():
    terms = extract_terms("Hello, hope you are well.")
    assert terms["brand"] is None
    assert terms["rate"] is None
    assert terms["deliverables"] == []
    assert terms["exclusivity"]["present"] is False
    assert terms["usage"]["type"] == "unknown"
    assert terms["payment"]["terms"] is None
