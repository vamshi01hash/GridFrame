# GridFrame — Multi-Dimensional Funnel & Revenue Analytics

**GridFrame** is a modular customer data and funnel analytics framework built around a **34-column structure** for data spreading, visibility, and root cause analysis. Designed as a flexible base skeleton that can be adapted to different organizational workflows or integrated into similar systems, it tracks **YoY** and **MoM** trends, bifurcates teams involved in passing along or securing a client meeting, measures sales rep and **SDR-wise revenue** and performance, and supports trend analysis, pattern recognition, and company-specific reporting.

## Overview

- **Data Spreading & Visibility:** Separates granular funnel, team, and attribution fields so patterns and anomalies stay clearly visible.
- **Root Cause Analysis:** Helps trace why conversion, handoff, or revenue outcomes shift across stages and teams.
- **Time & Revenue Tracking:** Supports **YoY** and **MoM** comparisons alongside **SDR-wise revenue** and rep/team performance.
- **Trend & Pattern Recognition:** Enables broader trend analysis, pattern recognition, and flexible adaptation depending on how a company operates.

## Repository Files

- `README.md` — Customizable overview of GridFrame's multi-dimensional funnel and revenue structure
- `run_gridframe.py` — Command-line runner for executing or dry-checking data runs
- `requirements.txt` — Python dependencies for running the workflow
- `.gitignore` — Excludes local spreadsheets, exports, logs, virtual environments, and secrets

## Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run a dry check:
   ```bash
   python run_gridframe.py --workbook path/to/your_sheet.csv --dry-run
   ```
