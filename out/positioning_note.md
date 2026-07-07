# Tenor: Canadian fixed-income positioning note

As of 2026-06-15. Curve and spreads illustrative; analytics computed from first principles.

## Government of Canada par curve

| Tenor (y) | Yield (%) |
|---|---|
| 0.25 | 2.70 |
| 0.5 | 2.72 |
| 1 | 2.80 |
| 2 | 2.95 |
| 3 | 3.05 |
| 5 | 3.20 |
| 7 | 3.32 |
| 10 | 3.45 |
| 30 | 3.70 |

## Portfolio risk summary

- Market value: **$212.5mm**
- Weighted yield: **3.76%**
- Modified duration: **8.52**
- Convexity: **114.8**
- Portfolio DV01: **$181,077 / bp**
- Green-bond allocation: **14.9%**

## Holdings

| Bond | Issuer | Mat (y) | Yield % | Mod dur | DV01 ($/bp) | MV ($mm) | Green |
|---|---|---|---|---|---|---|---|
| GOC-2030 | Canada | 5 | 3.20 | 4.60 | 18,250 | 39.6 |  |
| GOC-2035 | Canada | 10 | 3.45 | 8.46 | 29,102 | 34.4 |  |
| GOC-2055 | Canada | 30 | 3.70 | 18.24 | 26,377 | 14.5 |  |
| ONT-2035 | Ontario | 10 | 4.05 | 8.17 | 24,409 | 29.9 |  |
| ONT-G-35 | Ontario | 10 | 4.05 | 8.20 | 16,194 | 19.8 | Y |
| QC-2055 | Quebec | 30 | 4.34 | 16.80 | 29,537 | 17.6 |  |
| QC-G-35 | Quebec | 10 | 4.09 | 8.18 | 9,703 | 11.9 | Y |
| BC-2031 | British Columbia | 5 | 3.66 | 4.53 | 11,341 | 25.0 |  |
| ALB-2035 | Alberta | 10 | 4.17 | 8.13 | 16,164 | 19.9 |  |

## Key-rate duration (where the curve risk sits)

| Key tenor (y) | Contribution to duration |
|---|---|
| 2 | 0.00 |
| 5 | 1.39 |
| 10 | 4.50 |
| 30 | 2.63 |

## Relative value (provincial spread vs sector average)

| Bond | Issuer | Spread (bp) | vs avg (bp) | Call |
|---|---|---|---|---|
| ALB-2035 | Alberta | 72 | +11 | cheap |
| QC-2055 | Quebec | 64 | +3 | fair |
| QC-G-35 | Quebec | 64 | +3 | fair |
| ONT-2035 | Ontario | 60 | -1 | fair |
| ONT-G-35 | Ontario | 60 | -1 | fair |
| BC-2031 | British Columbia | 46 | -15 | rich |

## Scenario P&L (full reprice under curve moves)

| Scenario | Portfolio P&L ($mm) |
|---|---|
| Parallel +50bp | -8.76 |
| Parallel -50bp | +9.37 |
| Bear flattener (2y +40, 30y +10) | -4.40 |
| Bull steepener (2y -40, 30y -10) | +4.52 |

## Duration rebalance

Current duration **8.52**, target **6.50** (-2.02 years). That is a DV01 shift of about **$-42,944/bp**, achieved by trimming long-end GoC/Quebec 30s into front-end BC 5s.

## Recommendation

- **Trim duration** toward 6.5 into a flatter front end; the portfolio is long the 10y and 30y where most of the DV01 sits.
- **Relative value:** Alberta (ALB-2035) screens cheap at 72bp (+11bp vs the provincial average); add on spread.
- **ESG:** green allocation is 14.9%; rotating part of the Quebec 30s into Ontario/Quebec green 10s lifts the green sleeve while cutting duration, doing two jobs at once.
