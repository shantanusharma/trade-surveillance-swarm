# 🚀 Trade Surveillance Agent Swarm — Launch Prompt

## Prerequisites

1. **Claude Code** installed and updated to latest (Opus 4.6)
2. **Agent Teams enabled** — already configured in `.claude/settings.json`
3. **Data generated** — already done, check `data/trades.csv` and `data/orders.csv`

## Quick Start

### Step 1: Open the project in Claude Code
```bash
cd trade-surveillance-swarm
claude
```

### Step 2: Paste this prompt to launch the swarm

Copy and paste the entire block below into Claude Code:

---

```
Create an agent team for trade surveillance analysis. We have synthetic trade and order 
data in data/trades.csv and data/orders.csv with embedded anomalies. Read CLAUDE.md for 
the full architecture.

Spawn 3 teammates:

1. **Wash Trade Detector** — Analyze data/trades.csv. Find cases where the same trader 
   buys and sells the same symbol within 30 seconds at nearly identical prices. Look 
   especially at traders with IDs starting with T_WASH. Write a Python analysis script 
   to scripts/detect_wash_trades.py and a findings report to reports/wash_trades.md 
   with specific flagged events (timestamps, trader, symbol, quantities, prices).

2. **Spoofing Detector** — Analyze data/orders.csv. Find traders with abnormally high 
   cancel-to-fill ratios (>50%), especially with large order sizes. Look for patterns 
   where large orders are placed and rapidly cancelled. Write a Python analysis script 
   to scripts/detect_spoofing.py and a findings report to reports/spoofing.md with 
   specific flagged events.

3. **Coordinated Activity Detector** — Analyze BOTH data/trades.csv and data/orders.csv. 
   Find clusters where multiple different traders act on the same symbol within tight 
   time windows (< 2 minutes). Look for suspiciously synchronized behavior. Write a 
   Python analysis script to scripts/detect_coordination.py and a findings report to 
   reports/coordinated_activity.md with specific flagged clusters.

After all teammates complete their analyses, have them share and challenge each other's 
findings. Then synthesize everything into a unified surveillance report at 
reports/surveillance_report.md that:
- Summarizes all detected anomalies
- Identifies cross-pattern risks (traders flagged by multiple detectors)
- Assigns risk severity (HIGH/MEDIUM/LOW) to each finding
- Recommends follow-up actions

Require plan approval before teammates start writing code.
```

---

## What to Watch For

Once launched, you'll see:
- **Lead agent** creates the team and assigns tasks
- **3 teammates** spawn and begin independent analysis
- Each writes a Python detection script + findings report
- Agents **share findings** and challenge each other
- Lead produces **unified surveillance report**

### Interactive Controls
- `Shift+Up/Down` — Select a teammate to message directly
- Watch the shared task list update as agents complete work
- You can intervene at any point to redirect an agent

## Expected Findings

The synthetic data has these embedded anomalies:

| Anomaly Type | Traders | Details |
|---|---|---|
| Wash Trading | T_WASH_01, T_WASH_02 | 15 buy/sell pairs within 30s, same symbol, tight prices |
| Spoofing | T_SPOOF_01 | 80 orders with ~88% cancel rate, large sizes in TSLA/AMZN |
| Coordinated | T_COORD_01/02/03 | 8 clusters of synchronized buys in MSFT/GOOG |

## Cost Estimate

Agent Teams uses significantly more tokens than single sessions. For this PoC:
- ~4 agent sessions × ~10K tokens each ≈ **40-60K tokens**
- At Opus 4.6 pricing ($5/$25 per M tokens): **roughly $1-3**
- Much cheaper if teammates use Sonnet — add "Use Sonnet for each teammate" to the prompt

## Next Steps After PoC

If this works well, natural extensions include:
1. Add a **4th agent: Governance Monitor** that watches the other 3 agents' behavior
2. Stream real market data via websocket instead of CSV
3. Add temporal pattern detection (recurring anomalies across days)
4. Build a dashboard that visualizes agent findings in real-time
