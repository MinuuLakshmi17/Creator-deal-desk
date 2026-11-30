"""Creator Deal Desk API: analyze a pasted deal, score it, save history."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.extract import extract_terms
from app.score import score_deal
from app import ratecard

ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = ROOT / "data" / "samples"
STATIC_DIR = ROOT / "static"

app = FastAPI(title="Creator Deal Desk")


class AnalyzeRequest(BaseModel):
    text: str


class RatecardRequest(BaseModel):
    reel: float
    story: float
    post: float
    video: float
    cpm: float


def analyze_text(text):
    card = ratecard.get_ratecard()
    terms = extract_terms(text)
    result = score_deal(terms, card)
    return {"terms": terms, "score": result["score"],
            "breakdown": result["breakdown"], "flags": result["flags"],
            "counter": result["counter"], "summary": result["summary"],
            "card_value": result["card_value"], "ratecard": card}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/ratecard")
def get_card():
    return ratecard.get_ratecard()


@app.put("/api/ratecard")
def put_card(body: RatecardRequest):
    values = body.model_dump()
    for name, value in values.items():
        if value < 0:
            raise HTTPException(status_code=400,
                                detail=name + " must be zero or more.")
    return ratecard.set_ratecard(values)


@app.post("/api/analyze")
def analyze(body: AnalyzeRequest):
    if not body.text.strip():
        raise HTTPException(status_code=400,
                            detail="Paste a deal email or brief first.")
    return analyze_text(body.text)


@app.post("/api/deals")
def create_deal(body: AnalyzeRequest):
    if not body.text.strip():
        raise HTTPException(status_code=400,
                            detail="Paste a deal email or brief first.")
    result = analyze_text(body.text)
    brand = result["terms"]["brand"] or "Unknown brand"
    deal_id = ratecard.save_deal(brand, body.text, result["terms"],
                                 result["score"], result["summary"])
    return {"id": deal_id, **result}


@app.get("/api/deals")
def deals():
    return ratecard.list_deals()


@app.get("/api/deals/{deal_id}")
def one_deal(deal_id: int):
    deal = ratecard.get_deal(deal_id)
    if deal is None:
        raise HTTPException(status_code=404, detail="Deal not found.")
    return deal


@app.delete("/api/deals/{deal_id}")
def remove_deal(deal_id: int):
    if not ratecard.delete_deal(deal_id):
        raise HTTPException(status_code=404, detail="Deal not found.")
    return {"deleted": True}


@app.get("/api/compare")
def compare(ids: str):
    try:
        wanted = [int(part) for part in ids.split(",") if part.strip()]
    except ValueError:
        raise HTTPException(status_code=400,
                            detail="ids must be numbers separated by commas.")
    found = []
    for deal_id in wanted:
        deal = ratecard.get_deal(deal_id)
        if deal is None:
            raise HTTPException(status_code=404,
                                detail="Deal " + str(deal_id) + " not found.")
        found.append(deal)
    return found


@app.get("/api/samples")
def samples():
    out = []
    for path in sorted(SAMPLES_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        first = text.strip().splitlines()[0] if text.strip() else ""
        title = first.replace("SAMPLE: ", "").strip() or path.stem
        out.append({"id": path.stem, "title": title, "text": text})
    return out


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def index():
    return FileResponse(str(STATIC_DIR / "index.html"))
