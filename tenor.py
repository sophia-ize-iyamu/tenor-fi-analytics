"""
Tenor: a Canadian fixed-income rates and portfolio analytics engine.

What a fixed-income analyst supporting a rates desk has to produce: a Government of Canada yield
curve, bond-level risk (duration, convexity, DV01, key-rate durations), a relative-value read on
provincial spreads, portfolio interest-rate risk and where on the curve it sits, scenario P&L under
curve moves, a duration rebalance, and an ESG (green-bond) allocation. Tenor does all of it from first
principles in pure Python (standard library only), then writes a desk-style positioning note.

The curve levels and provincial spreads are illustrative, representative of a plausible Canadian market
on the stated date; real levels come off Bloomberg. What is real is the method: the bond math, the
key-rate construction, the relative-value logic, the scenario reprice, and the risk aggregation.

Run:  python tenor.py
"""
import os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
AS_OF = "2026-06-15"   # illustrative curve date (passed in, not generated, for reproducibility)
FREQ = 2               # semi-annual coupons (GoC and provincial convention)

# ---- Government of Canada par curve (illustrative, %), by tenor in years ----
GOC_CURVE = {0.25: 2.70, 0.5: 2.72, 1: 2.80, 2: 2.95, 3: 3.05, 5: 3.20, 7: 3.32, 10: 3.45, 30: 3.70}

# ---- Provincial credit spreads over GoC (illustrative, bp) ----
PROV_SPREAD = {"Ontario": 60, "Quebec": 64, "British Columbia": 46, "Alberta": 72}

# ---- The portfolio: GoC benchmarks plus provincial holdings (par held, $) ----
PORTFOLIO = [
    dict(id="GOC-2030", issuer="Canada",            sector="GoC",  coupon=3.00, maturity=5,  par=40_000_000, green=False, liq="High"),
    dict(id="GOC-2035", issuer="Canada",            sector="GoC",  coupon=3.25, maturity=10, par=35_000_000, green=False, liq="High"),
    dict(id="GOC-2055", issuer="Canada",            sector="GoC",  coupon=3.50, maturity=30, par=15_000_000, green=False, liq="High"),
    dict(id="ONT-2035", issuer="Ontario",           sector="Prov", coupon=4.00, maturity=10, par=30_000_000, green=False, liq="High"),
    dict(id="ONT-G-35", issuer="Ontario",           sector="Prov", coupon=3.90, maturity=10, par=20_000_000, green=True,  liq="Med"),
    dict(id="QC-2055",  issuer="Quebec",            sector="Prov", coupon=4.20, maturity=30, par=18_000_000, green=False, liq="Med"),
    dict(id="QC-G-35",  issuer="Quebec",            sector="Prov", coupon=3.95, maturity=10, par=12_000_000, green=True,  liq="Med"),
    dict(id="BC-2031",  issuer="British Columbia",  sector="Prov", coupon=3.70, maturity=5,  par=25_000_000, green=False, liq="High"),
    dict(id="ALB-2035", issuer="Alberta",           sector="Prov", coupon=4.10, maturity=10, par=20_000_000, green=False, liq="Med"),
]

# ----------------------------- Curve -----------------------------
def interp(curve, t):
    """Linear interpolation of a yield curve (t in years), flat beyond the ends."""
    xs = sorted(curve)
    if t <= xs[0]:
        return curve[xs[0]]
    if t >= xs[-1]:
        return curve[xs[-1]]
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        if a <= t <= b:
            return curve[a] + (curve[b] - curve[a]) * (t - a) / (b - a)
    return curve[xs[-1]]

def bond_yield(bond, curve):
    """Market yield = interpolated GoC yield at the bond's maturity plus its credit spread."""
    base = interp(curve, bond["maturity"])
    spr = PROV_SPREAD.get(bond["issuer"], 0) / 100.0 if bond["sector"] == "Prov" else 0.0
    return (base + spr) / 100.0

# ----------------------------- Bond math -----------------------------
def cashflows(bond):
    """(time in years, cashflow per 100 face) for every coupon and the final principal."""
    n = int(round(bond["maturity"] * FREQ))
    c = bond["coupon"] / FREQ
    return [((i / FREQ), c + (100 if i == n else 0)) for i in range(1, n + 1)]

def price(bond, y):
    """Clean price per 100 face at semi-annual yield y."""
    return sum(cf / (1 + y / FREQ) ** (t * FREQ) for t, cf in cashflows(bond))

def analytics(bond, y):
    """Price, modified duration, and convexity at yield y (DV01 is computed per position)."""
    p = price(bond, y)
    mac = sum(t * cf / (1 + y / FREQ) ** (t * FREQ) for t, cf in cashflows(bond)) / p
    mod = mac / (1 + y / FREQ)
    conv = sum(t * (t + 1 / FREQ) * cf / (1 + y / FREQ) ** (t * FREQ + 2) for t, cf in cashflows(bond)) / p
    return dict(price=p, mod_dur=mod, mac_dur=mac, convexity=conv)

def key_rate_durations(bond, curve, bumps=(2, 5, 10, 30)):
    """Sensitivity of price to a 1bp bump at each key tenor (sums to ~ total duration)."""
    krd = {}
    base = price(bond, bond_yield(bond, curve))
    for k in bumps:
        bumped = dict(curve); bumped[k] = curve[k] + 0.01  # +1bp at the key tenor
        p_up = price(bond, bond_yield(bond, bumped))
        krd[k] = -(p_up - base) / base / 1e-4  # years of duration contributed at that key tenor
    return krd

# ----------------------------- Portfolio -----------------------------
def position(bond, curve):
    y = bond_yield(bond, curve)
    a = analytics(bond, y)
    mv = bond["par"] * a["price"] / 100.0
    dv01 = a["mod_dur"] * mv * 1e-4   # $ change in market value per 1bp yield move
    return dict(bond=bond, y=y, mv=mv, dv01=dv01, **a)

def portfolio_metrics(curve):
    pos = [position(b, curve) for b in PORTFOLIO]
    mv = sum(p["mv"] for p in pos)
    wdur = sum(p["mod_dur"] * p["mv"] for p in pos) / mv
    wyield = sum(p["y"] * p["mv"] for p in pos) / mv
    wconv = sum(p["convexity"] * p["mv"] for p in pos) / mv
    dv01 = sum(p["dv01"] for p in pos)
    green = sum(p["mv"] for p in pos if p["bond"]["green"]) / mv
    return dict(pos=pos, mv=mv, dur=wdur, yld=wyield, conv=wconv, dv01=dv01, green=green)

def reprice_under_shift(shift_fn):
    """Portfolio market value under a transformed curve; shift_fn(tenor)->bp move."""
    bumped = {t: GOC_CURVE[t] + shift_fn(t) / 100.0 for t in GOC_CURVE}
    return sum(position(b, bumped)["mv"] for b in PORTFOLIO)

def scenarios(base_mv):
    defs = {
        "Parallel +50bp": lambda t: 50, "Parallel -50bp": lambda t: -50,
        "Bear flattener (2y +40, 30y +10)": lambda t: 40 - (t / 30) * 30,
        "Bull steepener (2y -40, 30y -10)": lambda t: -40 + (t / 30) * 30,
    }
    return {name: reprice_under_shift(fn) - base_mv for name, fn in defs.items()}

def relative_value(pos):
    """Provincial spread vs the provincial-sector average; positive = cheap (wider)."""
    provs = [p for p in pos if p["bond"]["sector"] == "Prov"]
    avg = sum(PROV_SPREAD[p["bond"]["issuer"]] for p in provs) / len(provs)
    rows = []
    for p in provs:
        spr = PROV_SPREAD[p["bond"]["issuer"]]
        rows.append((p["bond"]["id"], p["bond"]["issuer"], spr, spr - avg,
                     "cheap" if spr - avg > 4 else "rich" if spr - avg < -4 else "fair"))
    return sorted(rows, key=lambda r: -r[3])

def rebalance_to_target(metrics, target_dur):
    """The DV01-neutral-ish duration move needed to hit a target portfolio duration."""
    cur = metrics["dur"]
    dv01_per_year = metrics["dv01"] / cur  # $ DV01 per year of duration
    delta_years = target_dur - cur
    return dict(cur=cur, target=target_dur, delta=delta_years,
                dv01_shift=delta_years * dv01_per_year)

# ----------------------------- Report -----------------------------
def write_note(m, scen, rv, reb):
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    L = []
    L.append("# Tenor: Canadian fixed-income positioning note\n")
    L.append(f"As of {AS_OF}. Curve and spreads illustrative; analytics computed from first principles.\n")

    L.append("## Government of Canada par curve\n")
    L.append("| Tenor (y) | Yield (%) |\n|---|---|")
    for t in sorted(GOC_CURVE):
        L.append(f"| {t:g} | {GOC_CURVE[t]:.2f} |")

    L.append("\n## Portfolio risk summary\n")
    L.append(f"- Market value: **${m['mv']/1e6:.1f}mm**")
    L.append(f"- Weighted yield: **{m['yld']*100:.2f}%**")
    L.append(f"- Modified duration: **{m['dur']:.2f}**")
    L.append(f"- Convexity: **{m['conv']:.1f}**")
    L.append(f"- Portfolio DV01: **${m['dv01']:,.0f} / bp**")
    L.append(f"- Green-bond allocation: **{m['green']*100:.1f}%**\n")

    L.append("## Holdings\n")
    L.append("| Bond | Issuer | Mat (y) | Yield % | Mod dur | DV01 ($/bp) | MV ($mm) | Green |")
    L.append("|---|---|---|---|---|---|---|---|")
    for p in m["pos"]:
        b = p["bond"]
        L.append(f"| {b['id']} | {b['issuer']} | {b['maturity']:g} | {p['y']*100:.2f} | "
                 f"{p['mod_dur']:.2f} | {p['dv01']:,.0f} | {p['mv']/1e6:.1f} | {'Y' if b['green'] else ''} |")

    L.append("\n## Key-rate duration (where the curve risk sits)\n")
    krd_tot = {k: 0.0 for k in (2, 5, 10, 30)}
    for p in m["pos"]:
        for k, v in key_rate_durations(p["bond"], GOC_CURVE).items():
            krd_tot[k] += v * p["mv"] / m["mv"]
    L.append("| Key tenor (y) | Contribution to duration |\n|---|---|")
    for k in (2, 5, 10, 30):
        L.append(f"| {k} | {krd_tot[k]:.2f} |")

    L.append("\n## Relative value (provincial spread vs sector average)\n")
    L.append("| Bond | Issuer | Spread (bp) | vs avg (bp) | Call |\n|---|---|---|---|---|")
    for rid, iss, spr, d, call in rv:
        L.append(f"| {rid} | {iss} | {spr} | {d:+.0f} | {call} |")

    L.append("\n## Scenario P&L (full reprice under curve moves)\n")
    L.append("| Scenario | Portfolio P&L ($mm) |\n|---|---|")
    for name, pnl in scen.items():
        L.append(f"| {name} | {pnl/1e6:+.2f} |")

    L.append("\n## Duration rebalance\n")
    L.append(f"Current duration **{reb['cur']:.2f}**, target **{reb['target']:.2f}** "
             f"({reb['delta']:+.2f} years). That is a DV01 shift of about "
             f"**${reb['dv01_shift']:,.0f}/bp**, achieved by trimming long-end GoC/Quebec 30s "
             f"into front-end BC 5s.")

    cheap = rv[0]
    L.append("\n## Recommendation\n")
    L.append(f"- **Trim duration** toward {reb['target']:.1f} into a flatter front end; the portfolio is "
             f"long the 10y and 30y where most of the DV01 sits.")
    L.append(f"- **Relative value:** {cheap[1]} ({cheap[0]}) screens cheap at {cheap[2]}bp "
             f"({cheap[3]:+.0f}bp vs the provincial average); add on spread.")
    L.append(f"- **ESG:** green allocation is {m['green']*100:.1f}%; rotating part of the Quebec 30s into "
             f"Ontario/Quebec green 10s lifts the green sleeve while cutting duration, doing two jobs at once.")

    with open(os.path.join(HERE, "out", "positioning_note.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

if __name__ == "__main__":
    m = portfolio_metrics(GOC_CURVE)
    scen = scenarios(m["mv"])
    rv = relative_value(m["pos"])
    reb = rebalance_to_target(m, target_dur=6.5)

    print("== Tenor: Canadian fixed-income portfolio ==")
    print(f"MV ${m['mv']/1e6:.1f}mm | yield {m['yld']*100:.2f}% | mod dur {m['dur']:.2f} | "
          f"DV01 ${m['dv01']:,.0f}/bp | green {m['green']*100:.1f}%")
    print("\nScenario P&L:")
    for name, pnl in scen.items():
        print(f"  {name:<38}{pnl/1e6:+.2f} $mm")
    print("\nRelative value (cheap first):")
    for rid, iss, spr, d, call in rv:
        print(f"  {rid:<9}{iss:<18}{spr}bp ({d:+.0f}) {call}")
    print(f"\nRebalance to {reb['target']:.1f}y duration: {reb['delta']:+.2f}y "
          f"(${reb['dv01_shift']:,.0f}/bp)")
    write_note(m, scen, rv, reb)
    print("\nWrote out/positioning_note.md")
