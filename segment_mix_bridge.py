"""Audit consolidated segment revenue and profit changes with exact bridge reconciliation."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: expected a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label}: expected a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{label}: expected a finite number")
    return result


def nonnegative(value, label):
    result = number(value, label)
    if result < 0:
        raise ValueError(f"{label}: cannot be negative")
    return result


def iso(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if str(parsed) != value:
        raise ValueError("date must be YYYY-MM-DD")
    return parsed


def identifier(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")
    return value.strip()


def analyze(data):
    tolerance=nonnegative(data.get("tolerance","0.01"),"tolerance")
    rows=data["segments"]
    if not isinstance(rows,list) or not rows:
        raise ValueError("segments required")
    names=set()
    prior_total=prior_profit=current_total=current_profit=Decimal(0)
    bridge_revenue_effect=bridge_margin_effect=Decimal(0)
    result=[]
    for row in rows:
        name=identifier(row["name"],"segment name")
        if name in names:
            raise ValueError("duplicate segment")
        names.add(name)
        r0=nonnegative(row["prior_revenue"],"prior revenue")
        r1=nonnegative(row["current_revenue"],"current revenue")
        p0=number(row["prior_profit"],"prior profit")
        p1=number(row["current_profit"],"current profit")
        if (r0==0 and p0!=0) or (r1==0 and p1!=0):
            raise ValueError("nonzero segment profit at zero revenue; allocate as a reconciling item")
        m0=p0/r0 if r0 else Decimal(0)
        m1=p1/r1 if r1 else Decimal(0)
        # Define volume effect at prior margin and residual as margin effect.
        revenue_effect=(r1-r0)*m0
        margin_effect=p1-p0-revenue_effect
        prior_total+=r0;prior_profit+=p0;current_total+=r1;current_profit+=p1
        bridge_revenue_effect+=revenue_effect;bridge_margin_effect+=margin_effect
        result.append({"name":name,"revenue_change":r1-r0,"profit_change":p1-p0,
                        "prior_margin":m0 if r0 else None,"current_margin":m1 if r1 else None,
                        "revenue_effect_at_prior_margin":revenue_effect,"remaining_margin_effect":margin_effect})
    def recon(period,sales,profit):
        obj=data[period]
        revenue_adjustment=number(obj["revenue_reconciling_item"],"revenue_reconciling_item")
        profit_adjustment=number(obj["profit_reconciling_item"],"profit_reconciling_item")
        reported_revenue=nonnegative(obj["reported_revenue"],"reported revenue")
        reported_profit=number(obj["reported_profit"],"reported profit")
        rr=reported_revenue-sales-revenue_adjustment
        pr=reported_profit-profit-profit_adjustment
        return {"reported_revenue":reported_revenue,"reported_profit":reported_profit,
                "revenue_residual":rr,"profit_residual":pr,
                "revenue_adjustment":revenue_adjustment,"profit_adjustment":profit_adjustment,
                "reconciled":abs(rr)<=tolerance and abs(pr)<=tolerance}
    old=recon("prior",prior_total,prior_profit)
    new=recon("current",current_total,current_profit)
    adj_delta=new["profit_adjustment"]-old["profit_adjustment"]
    reported_delta=new["reported_profit"]-old["reported_profit"]
    return {"segments":result,"prior":old,"current":new,
            "reported_profit_change":reported_delta,"segment_revenue_effect":bridge_revenue_effect,
            "segment_margin_effect":bridge_margin_effect,"unallocated_profit_effect":adj_delta,
            "bridge_residual":reported_delta-bridge_revenue_effect-bridge_margin_effect-adj_delta,
            "reconciled":old["reconciled"] and new["reconciled"]}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON input file, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, parse_float=Decimal)
        else:
            with open(args.input, encoding="utf-8") as stream:
                data = json.load(stream, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        report = analyze(data)
        print(json.dumps(report, default=str, indent=2, sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
