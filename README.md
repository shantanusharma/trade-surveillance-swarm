# Trade Surveillance Agent Swarm

**A proof-of-concept using Claude Code Agent Teams for multi-agent trade surveillance in financial services.**

## What This Is

A ready-to-run project that demonstrates Anthropic's new Agent Teams feature (Opus 4.6) applied to a financial services use case: detecting wash trading, spoofing, and coordinated market activity using a swarm of specialized AI agents.

## Project Structure

```
trade-surveillance-swarm/
├── CLAUDE.md                    # Agent team configuration (read by Claude Code)
├── LAUNCH.md                    # Step-by-step launch instructions + prompt
├── README.md                    # This file
├── .claude/
│   └── settings.json            # Enables Agent Teams experimental feature
├── data/
│   ├── trades.csv               # 554 synthetic trades (with wash trade anomalies)
│   └── orders.csv               # 704 synthetic orders (with spoofing anomalies)
├── scripts/
│   └── generate_data.py         # Data generator (already run, re-run to regenerate)
└── reports/                     # Agent outputs land here
```

## Embedded Anomalies

The synthetic data contains 3 types of planted anomalies for the agents to discover:

| Type | Signal | Traders | Count |
|------|--------|---------|-------|
| Wash Trading | Buy/sell same symbol within 30s, matching quantities | T_WASH_01, T_WASH_02 | 15 pairs |
| Spoofing | 88% order cancellation rate, large sizes | T_SPOOF_01 | 80 orders |
| Coordinated Activity | 3 traders buying same symbol within 2 min | T_COORD_01/02/03 | 8 clusters |

## Requirements

- Claude Code (latest, with Opus 4.6)
- Claude Max or API plan (Agent Teams uses multiple sessions)
- Python 3.x (for data generation and analysis scripts)

## Quick Start

See `LAUNCH.md` for complete instructions. The short version:

```bash
cd trade-surveillance-swarm
claude
# Then paste the launch prompt from LAUNCH.md
```

## Architecture

```
          ┌──────────────┐
          │  LEAD AGENT  │ ← synthesizes findings, produces unified report
          └──────┬───────┘
     ┌───────────┼───────────┐
     ▼           ▼           ▼
┌─────────┐ ┌─────────┐ ┌─────────┐
│  WASH   │ │ SPOOF   │ │ COORD   │
│ DETECT  │ │ DETECT  │ │ DETECT  │
└─────────┘ └─────────┘ └─────────┘
  trades.csv  orders.csv  both files
```

## Author

Shantanu Sharma, Ph.D. — [shantanusharma.com](https://www.shantanusharma.com)
