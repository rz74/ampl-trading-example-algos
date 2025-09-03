# AMPL Algo — `user_data` Skeleton (Docker + Freqtrade)

This is a **drop-in** `user_data/` skeleton for your Freqtrade Docker workflow.
It is set up for:
- Stage 1: **Backtests** across multiple algos and parameter sets (sweeps).
- Stage 2: **Results for the web** — an auto-built `results/manifest.json` and a tiny static site in `web/` to browse runs.

> Place this entire folder as `freqtrade/user_data/` (next to Freqtrade's `docker-compose.yml`).

## Quick Start

1) **Bootstrap** (from Freqtrade repo root):
```bash
docker compose run --rm freqtrade create-userdir --userdir user_data
# Replace that generated user_data/ with this skeleton (or copy files into it).
```

2) **Create config** (edit exchange/stake, etc.):
```bash
docker compose run --rm freqtrade new-config --config user_data/config.json
```

3) **Download data** (example: AMPL/USDT 1h):
```bash
docker compose run --rm freqtrade download-data   --exchange binance --days 365 -t 1h -p AMPL/USDT
```

4) **Run a single backtest**:
```bash
docker compose run --rm freqtrade backtesting   --config user_data/config.json   --strategy AMPLBaseline   -i 1h
```

5) **Run sweeps** (from repo root — uses Docker under the hood):
```bash
bash user_data/sweep.sh
# or with explicit lists (space-separated)
STRATEGIES="AMPLBaseline MeanReversionAMPL MomentumAMPL" PARAMSETS="baseline meanrev_default momentum_fast" bash user_data/sweep.sh
```

6) **Open the mini site** (static preview of results):
- After the first sweep, open `user_data/web/index.html` in a browser.
- Or host `user_data/web/` via any static server (Netlify, GitHub Pages, etc.).

## Layout

```
user_data/
├── config.json                      # Your exchange/stake config (generated/edited)
├── strategies/
│   ├── _base_param_json_mixin.py    # Helper to load params/*.json by name
│   ├── AMPLBaseline.py              # EMA cross + ATR stop
│   ├── MeanReversionAMPL.py         # RSI-based MR
│   └── MomentumAMPL.py              # MACD/EMA momentum
├── params/
│   ├── baseline.json
│   ├── meanrev_default.json
│   └── momentum_fast.json
├── scripts/
│   └── collect_results.py           # Collate backtest JSONs into results/manifest.json
├── sweep.sh                         # Docker-friendly sweep runner
├── results/                         # All combined outputs (created by sweep/collect)
│   └── manifest.json
└── web/
    ├── index.html                   # Tiny UI that reads results/manifest.json
    └── app.js
```

## Notes
- Strategies can read **external JSON params** by `PARAMS_NAME` (e.g., `baseline`) and will load `params/{PARAMS_NAME}.json` automatically. You can also override via env `PARAMS_NAME` in `sweep.sh`.
- `sweep.sh` runs `freqtrade backtesting` per strategy/paramset, then `scripts/collect_results.py` aggregates summaries + equity curves (if available) to `results/manifest.json` for the web.
- For Stage 2 (live website with visitor‑controlled sweeps), we'll wrap the same entrypoints behind a simple API or job queue. The file formats here are future‑proof for that.
