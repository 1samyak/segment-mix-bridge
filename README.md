# Segment mix bridge

Reported operating profit may change because segment revenues changed, margins changed or eliminations and unallocated costs moved. This tool separates these arithmetic effects and checks whether the segment totals reconcile to consolidated figures in both periods.

```sh
python segment_mix_bridge.py example.json
```

The two-segment [synthetic example](example.json) reports aggregate profit growing from 25 to 34. The resulting bridge is:

| Effect | Profit change |
| --- | ---: |
| Revenue changes valued at prior margins | +5 |
| Remaining segment margin effect | +6 |
| Unallocated profit reconciling item | -2 |
| Total reported change | +9 |
| Bridge residual | 0 |

A mismatched reported total yields a visible residual. The revenue effect and remaining margin change are an algebraic decomposition, not causal attribution.

## Build the input

For each segment, enter comparable earlier and later revenue and profit. Supply signed consolidated revenue/profit reconciling items for both periods. A new segment needs a zero prior row and its initial profit is categorized as remaining margin effect; nonzero profit at zero revenue belongs in a reconciling item. Unique names and consistent currency, scale, period definitions and accounting basis are required.

Acquisitions and revised segment definitions are not harmonized automatically. Review [IFRS 8 Operating Segments](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-8-operating-segments/) for reporting context; the bridge is not a compliance assessment.

Python 3.10+, no external imports. Decimal outputs are strings. Tests: `python -m unittest -v`. MIT.
