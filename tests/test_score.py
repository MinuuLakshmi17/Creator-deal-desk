"""Scoring tests: exact expected scores for the three seeded deals."""

from pathlib import Path

from app.extract import extract_terms
from app.ratecard import DEFAULT_CARD
from app.score import score_deal

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def load(name):
    return (SAMPLES / name).read_text(encoding="utf-8")


def test_glow_scores_95():
    result = score_deal(extract_terms(load("good_glow.txt")), DEFAULT_CARD)
    assert result["score"] == 95
    assert result["card_value"] == 1400
    assert result["flags"] == []
    assert result["counter"] == "This deal is strong. Accept as offered."
    assert "2 stories" in result["summary"]
    assert "storys" not in result["summary"]
    points = {b["label"]: b["points"] for b in result["breakdown"]}
    assert points == {"Rate vs card": 40, "Exclusivity": 15,
                      "Usage rights": 15, "Payment": 15, "Timeline": 10}


def test_fitfuel_scores_72_with_rate_flag():
    result = score_deal(extract_terms(load("low_rate_fitfuel.txt")),
                        DEFAULT_CARD)
    assert result["score"] == 72
    assert result["card_value"] == 2000
    assert len(result["flags"]) == 1
    assert result["flags"][0]["level"] == "amber"
    assert "below the card" in result["flags"][0]["text"]
    assert "$2,000" in result["counter"]
    points = {b["label"]: b["points"] for b in result["breakdown"]}
    assert points["Rate vs card"] == 12


def test_novatech_scores_50_with_two_red_flags():
    result = score_deal(extract_terms(load("bad_terms_novatech.txt")),
                        DEFAULT_CARD)
    assert result["score"] == 50
    assert result["card_value"] == 1600
    reds = [f for f in result["flags"] if f["level"] == "red"]
    ambers = [f for f in result["flags"] if f["level"] == "amber"]
    assert len(reds) == 2
    assert len(ambers) == 2
    assert "30 percent usage uplift" in result["counter"]
    assert "30 days" in result["counter"]
    assert "net 30" in result["counter"]
    assert "rush fee" in result["counter"]
    assert "Score: 50 out of 100" in result["summary"]
    assert "NovaTech" in result["summary"]


def test_missing_rate_is_neutral_not_zero():
    terms = extract_terms("Hi, we love your work. No numbers here at all.")
    result = score_deal(terms, DEFAULT_CARD)
    points = {b["label"]: b["points"] for b in result["breakdown"]}
    assert points["Rate vs card"] == 20
    assert any(f["level"] == "amber" for f in result["flags"])
