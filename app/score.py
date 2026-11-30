"""Scoring engine: score a deal 0 to 100 against the rate card.

Weights add to 100. Rate 40, exclusivity 20, usage rights 15,
payment 15, timeline 10. Every point is explained in the breakdown,
and every flag and counter suggestion follows from the same numbers.
"""

import math


def card_value(deliverables, ratecard):
    """Card value of the deliverables, or None if it cannot be computed."""
    if not deliverables:
        return None
    total = 0.0
    for item in deliverables:
        rate = ratecard.get(item["format"])
        if rate is None:
            return None
        total += rate * item["count"]
    return total


def _round_up_50(value):
    return int(math.ceil(value / 50.0) * 50)


def _money(value):
    return "$" + format(int(round(value)), ",d")


def score_deal(terms, ratecard):
    breakdown = []
    flags = []

    # Rate, 40 points
    value = card_value(terms["deliverables"], ratecard)
    rate = terms["rate"]
    if rate is None or value is None:
        rate_points = 20
        if rate is None:
            note = "No rate found in the text, so the rate could not be checked."
        else:
            note = "No deliverables found in the text, so the card value could not be computed."
        flags.append({"level": "amber",
                      "text": "Rate could not be verified against the card."})
    else:
        ratio = rate / value if value > 0 else 1.0
        if ratio >= 1:
            rate_points = 40
            note = ("Offer " + _money(rate) + " meets or beats the card value "
                    + _money(value) + ".")
        else:
            rate_points = int(round(40 * ratio))
            note = ("Offer " + _money(rate) + " is below the card value "
                    + _money(value) + ".")
            flags.append({"level": "amber",
                          "text": "Rate is below the card value."})
    breakdown.append({"label": "Rate vs card", "points": rate_points,
                      "max": 40, "note": note})

    # Exclusivity, 20 points
    ex = terms["exclusivity"]
    if not ex["present"]:
        ex_points = 20
        ex_note = "No exclusivity asked for."
    elif ex["days"] is None:
        ex_points = 10
        ex_note = "Exclusivity is mentioned but no length is given."
        flags.append({"level": "amber",
                      "text": "Exclusivity length is not stated."})
    elif ex["days"] <= 30:
        ex_points = 20
        ex_note = "Exclusivity is " + str(ex["days"]) + " days, within 30 days."
    elif ex["days"] <= 90:
        if ex["premium"]:
            ex_points = 15
            ex_note = ("Exclusivity is " + str(ex["days"])
                       + " days but a premium is paid for it.")
        else:
            ex_points = 10
            ex_note = ("Exclusivity is " + str(ex["days"])
                       + " days with no premium.")
            flags.append({"level": "amber",
                          "text": "Exclusivity over 30 days with no premium."})
    else:
        if ex["premium"]:
            ex_points = 10
            ex_note = ("Exclusivity is " + str(ex["days"])
                       + " days, but a premium is paid for it.")
        else:
            ex_points = 0
            ex_note = ("Exclusivity is " + str(ex["days"])
                       + " days with no premium.")
            flags.append({"level": "red",
                          "text": "Exclusivity over 90 days with no premium."})
    breakdown.append({"label": "Exclusivity", "points": ex_points,
                      "max": 20, "note": ex_note})

    # Usage rights, 15 points
    usage = terms["usage"]
    if usage["type"] == "paid" and not usage["uplift"]:
        usage_points = 0
        usage_note = "Paid ads usage with no uplift."
        flags.append({"level": "red",
                      "text": "Paid ads usage with no uplift."})
    elif usage["type"] == "paid":
        usage_points = 15
        usage_note = "Paid ads usage with an uplift."
    elif usage["type"] == "organic":
        usage_points = 15
        usage_note = "Organic use only."
    else:
        usage_points = 15
        usage_note = "No usage terms found, assumed organic."
    breakdown.append({"label": "Usage rights", "points": usage_points,
                      "max": 15, "note": usage_note})

    # Payment, 15 points
    pay = terms["payment"]
    if pay["days"] is None:
        pay_points = 10
        pay_note = "No payment terms found."
        flags.append({"level": "amber",
                      "text": "Payment terms are not stated."})
    elif pay["days"] <= 30:
        pay_points = 15
        pay_note = "Payment is " + pay["terms"] + "."
    elif pay["days"] < 60:
        pay_points = 10
        pay_note = "Payment is " + pay["terms"] + "."
        flags.append({"level": "amber",
                      "text": "Payment is slower than net 30."})
    else:
        pay_points = 5
        pay_note = "Payment is " + pay["terms"] + "."
        flags.append({"level": "amber",
                      "text": "Payment is net 60 or slower."})
    breakdown.append({"label": "Payment", "points": pay_points,
                      "max": 15, "note": pay_note})

    # Timeline, 10 points
    timeline = terms["timeline"]
    if timeline["days"] is None:
        tl_points = 10
        tl_note = "No deadline found."
    elif timeline["days"] >= 7:
        tl_points = 10
        tl_note = "Deliverables due in " + str(timeline["days"]) + " days."
    else:
        if terms["rush_fee"]:
            tl_points = 10
            tl_note = ("Deliverables due in " + str(timeline["days"])
                       + " days but a rush fee is paid.")
        else:
            tl_points = 5
            tl_note = ("Deliverables due in " + str(timeline["days"])
                       + " days with no rush fee.")
            flags.append({"level": "amber",
                          "text": "Tight deadline with no rush fee."})
    breakdown.append({"label": "Timeline", "points": tl_points,
                      "max": 10, "note": tl_note})

    total = sum(item["points"] for item in breakdown)
    counter = build_counter(terms, ratecard, value, breakdown)
    summary = build_summary(terms, total, breakdown, flags, counter, value)
    return {"score": total, "breakdown": breakdown, "flags": flags,
            "counter": counter, "summary": summary,
            "card_value": value}


def build_counter(terms, ratecard, value, breakdown):
    parts = []
    rate_points = breakdown[0]["points"]
    if terms["rate"] is not None and value is not None and rate_points < 40:
        parts.append("Ask " + _money(_round_up_50(value))
                     + ", the card value for these deliverables.")
    ex = terms["exclusivity"]
    if ex["present"] and ex["days"] is not None and ex["days"] > 30 \
            and not ex["premium"]:
        parts.append("Limit exclusivity to 30 days or add a 25 percent "
                     "exclusivity premium.")
    if terms["usage"]["type"] == "paid" and not terms["usage"]["uplift"]:
        parts.append("Add a 30 percent usage uplift for paid ads, or limit "
                     "use to organic only.")
    pay = terms["payment"]
    if pay["days"] is not None and pay["days"] >= 60:
        parts.append("Ask for net 30 payment.")
    timeline = terms["timeline"]
    if timeline["days"] is not None and timeline["days"] < 7 \
            and not terms["rush_fee"]:
        parts.append("Ask for a 25 percent rush fee or a later deadline.")
    if not parts:
        return "This deal is strong. Accept as offered."
    return " ".join(parts)


def build_summary(terms, total, breakdown, flags, counter, value):
    lines = []
    brand = terms["brand"] or "Unknown brand"
    lines.append("Deal: " + brand)
    lines.append("Score: " + str(total) + " out of 100")
    if terms["rate"] is not None:
        rate_line = "Offer: " + _money(terms["rate"])
        if value is not None:
            rate_line += " vs card value " + _money(value)
        lines.append(rate_line)
    if terms["deliverables"]:
        items = []
        for item in terms["deliverables"]:
            name = item["format"]
            if item["count"] > 1 and name == "story":
                name = "stories"
            elif item["count"] > 1:
                name = name + "s"
            items.append(str(item["count"]) + " " + name)
        lines.append("Deliverables: " + ", ".join(items))
    ex = terms["exclusivity"]
    if ex["present"] and ex["days"] is not None:
        lines.append("Exclusivity: " + str(ex["days"]) + " days")
    elif ex["present"]:
        lines.append("Exclusivity: yes, length not stated")
    else:
        lines.append("Exclusivity: none")
    lines.append("Usage: " + terms["usage"]["type"])
    if terms["payment"]["terms"]:
        lines.append("Payment: " + terms["payment"]["terms"])
    if flags:
        lines.append("Flags:")
        for flag in flags:
            lines.append("  " + flag["level"].upper() + ": " + flag["text"])
    else:
        lines.append("Flags: none")
    lines.append("Suggested counter: " + counter)
    return "\n".join(lines)
