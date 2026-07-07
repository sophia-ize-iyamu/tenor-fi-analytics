# Tenor: a Canadian fixed-income rates and portfolio analytics engine

What does a fixed-income analyst supporting a rates desk actually have to produce? A Government of
Canada yield curve. Bond-level risk: duration, convexity, DV01, and where on the curve that risk sits
(key-rate durations). A relative-value read on provincial spreads. Portfolio interest-rate risk and its
P&L under curve moves. A duration rebalance. And, increasingly, an ESG (green-bond) allocation. Tenor
does all of it from first principles in **pure Python (standard library only)** and writes a desk-style
positioning note.

## What it does
- **Builds the GoC par curve** and interpolates a yield for any maturity.
- **Prices every bond and computes its risk** from the cash flows: yield, modified and Macaulay
  duration, convexity, and DV01.
- **Key-rate durations** at the 2y / 5y / 10y / 30y nodes, so you can see *where* on the curve the
  portfolio's interest-rate risk is concentrated, not just the total.
- **Relative value** on the provincial sleeve: each issuer's spread to Government of Canada versus the
  provincial-sector average, flagged rich / fair / cheap.
- **Portfolio risk**: market value, weighted yield, modified duration, convexity, and total DV01.
- **Scenario P&L** by fully repricing the book under parallel shifts, a bear flattener, and a bull
  steepener, not a duration approximation.
- **Duration rebalance** to a target, with the DV01 shift it implies.
- **ESG overlay**: green-bond allocation, and a rebalance that lifts the green sleeve while cutting
  duration at the same time.
- Writes a full **positioning note** to `out/positioning_note.md`.

## Headline (base case, illustrative book)
A ~$212mm book: weighted yield ~3.8%, modified duration ~8.5, DV01 ~$181k/bp, ~15% green. A +50bp
parallel move costs about $8.8mm; the book screens long the 10y and 30y, Alberta screens cheap on
spread, and rotating long-end Quebec into Ontario/Quebec green 10s cuts duration and lifts the green
sleeve together. Every figure recomputes from the curve and holdings in the file.

## The data
Real GoC levels and provincial spreads come off Bloomberg; here they are **illustrative, representative
of a plausible Canadian market on the stated date** (`AS_OF` in the file). The point is the method, not
the specific levels: the curve build, the cash-flow bond math, the key-rate construction, the
relative-value logic, the full-reprice scenarios, and the risk aggregation are all real.

## Run it
Standard library only, no installs.
```bash
python tenor.py
```
You will see the portfolio risk, scenario P&L, relative-value calls, and the rebalance in the console,
and a full `out/positioning_note.md`.

## Concepts and references
- **Duration / convexity / DV01:** standard measures of a bond's first- and second-order sensitivity to
  yield; DV01 is the dollar value of a one-basis-point move.
- **Key-rate durations:** decompose curve risk by tenor (Ho), so hedging and positioning target the
  right part of the curve rather than a single parallel number.
- **Provincial relative value:** Canadian provincial bonds trade at a credit spread to Government of
  Canada; richness/cheapness is read against the sector.
- **Scenario reprice:** repricing under parallel and non-parallel (steepener / flattener) curve moves is
  how a desk stresses rate risk beyond a linear duration estimate.

## References
The methodology follows standard fixed-income texts and sources:
- Tuckman, B. & Serrat, A. *Fixed Income Securities: Tools for Today's Markets* (curve, duration, convexity).
- Fabozzi, F. J. *Bond Markets, Analysis, and Strategies* (pricing, risk, portfolio).
- Ho, T. S. Y. (1992). "Key Rate Durations: Measures of Interest Rate Risks," *Journal of Fixed Income*.
- Bank of Canada, benchmark Government of Canada bond yields and yield-curve data (the levels the curve is calibrated to resemble).
- CFA Institute Program Curriculum, Fixed Income (duration, convexity, term structure).

## Limitations
The curve and spreads are illustrative and the book is synthetic, so the figures are not a live
portfolio. The curve is treated as par-yield with linear interpolation (no bootstrapped zero curve or
OIS discounting), credit spreads are static rather than curve-dependent, and there is no accrued-interest
or settlement detail. The point is to show I can build the analytics a fixed-income desk runs, on
Canadian rates and provincial credit, end to end in code.
