import json, os, glob, re
from pathlib import Path
from datetime import datetime

USERDATA = Path(os.getenv("FT_USERDATA_DIR", "user_data"))
SRC = USERDATA / "backtest_results"
OUTDIR = USERDATA / "results"
OUTDIR.mkdir(parents=True, exist_ok=True)
MANIFEST = OUTDIR / "manifest.json"

def parse_filename(fn: str):
    # Freqtrade backtest files often look like: backtest-result-<strategy>_<time>.json
    base = os.path.basename(fn)
    m = re.match(r'.*backtest.*(?P<strategy>[A-Za-z0-9_]+).*\.json', base)
    strategy = m.group("strategy") if m else "unknown"
    return strategy

def load_json(fp: Path):
    try:
        with fp.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        return {"_error": str(e), "_file": str(fp)}

def summarize(bt: dict):
    # Extract key fields (robust to different versions)
    strat = bt.get("strategy", "unknown")
    timeframe = bt.get("timeframe", "unknown")
    pairlist = bt.get("pairlist", [])
    totals = bt.get("strategy_comparison", [{}])
    # take first strategy stats if present
    if isinstance(totals, list) and totals:
        stats = totals[0]
    elif isinstance(totals, dict):
        stats = totals
    else:
        stats = {}

    # Equity curve: some versions include `total_profit` over time — fallback empty.
    curve = bt.get("equity_curve", [])
    return {
        "strategy": strat,
        "timeframe": timeframe,
        "pairs": pairlist,
        "stats": {
            "trades": stats.get("trades"),
            "profit_total_abs": stats.get("profit_total_abs"),
            "profit_total": stats.get("profit_total"),
            "profit_mean": stats.get("profit_mean"),
            "max_drawdown": stats.get("max_drawdown"),
            "sharpe": stats.get("sharpe"),
            "sortino": stats.get("sortino"),
            "winrate": stats.get("winrate"),
        },
        "equity_curve": curve
    }

def main():
    entries = []
    for fp in glob.glob(str(SRC / "*.json")):
        j = load_json(Path(fp))
        strat_in_file = j.get("strategy") or parse_filename(fp)
        # Try to recover paramset from env stamping if present
        paramset = j.get("params_name") or j.get("_params_name") or "unknown"
        entries.append({
            "file": os.path.basename(fp),
            "strategy": strat_in_file,
            "paramset": paramset,
            "summary": summarize(j),
        })
    payload = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "entries": entries,
    }
    with MANIFEST.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {MANIFEST} with {len(entries)} entries.")

if __name__ == "__main__":
    main()
