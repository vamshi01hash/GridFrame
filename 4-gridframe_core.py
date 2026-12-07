"""GridFrame Core Engine — Multi-Dimensional Funnel & Revenue Analytics.

Provides a modular 34-column customer data management schema, record normalization,
multi-dimensional funnel/handoff/revenue aggregation, and root-cause diagnostic helpers
designed to be adapted across CRM, reporting, and analytics workflows.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence
import pandas as pd

EMPTY_VALUE = "NA"

HEADERS_34: list[str] = [
    "Year",
    "Meeting Completed Quarter",
    "Meeting Completed Month",
    "Meeting Date",
    "Team",
    "Rep Name",
    "Rep's Manager Name",
    "Lead Owner Name",
    "Client Name",
    "Source of Meeting (Call / Email / LinkedIn/ Text)",
    "CRM Record Link",
    "Job Title",
    "Job Level",
    "Company Name",
    "Company's CRM ID",
    "Company Type",
    "Meeting Type",
    "Account Activated (Yes / No) > $5K",
    "DM / NON  DM Meeting",
    "Segment ID",
    "Segment ID Category",
    "Lead / Contact Type",
    "SIL/ MQL",
    "MQL Category",
    "MQL Source",
    "Source (Outbound / Account Penetration / Marketing)",
    "Credit Type",
    "Credit Owner",
    "Program Discussion",
    "Practice Area",
    "Data / AI / NA",
    "Vendor",
    "Campaign",
    "Need Category",
]


def normalize_header(header: object) -> str:
  """Normalize column headers for case-insensitive and whitespace-safe matching."""
  return " ".join(str(header or "").strip().lower().split())


def clean_field_value(value: object, empty_token: str = EMPTY_VALUE) -> str:
  """Normalize missing, blank, or dash-only values to a consistent placeholder."""
  text = str(value or "").replace("\r", " ").replace("\n", " ").strip()
  if not text or text == "-" or set(text) == {"-"} or text.lower() in {"na", "n/a", "none", "null"}:
    return empty_token
  return text


def normalize_record(record: dict[str, object], empty_token: str = EMPTY_VALUE) -> dict[str, str]:
  """Map an input record dictionary onto the canonical 34-column GridFrame schema."""
  normalized_input = {normalize_header(k): v for k, v in record.items()}
  row: dict[str, str] = {}
  for col in HEADERS_34:
    raw_val = normalized_input.get(normalize_header(col), empty_token)
    row[col] = clean_field_value(raw_val, empty_token=empty_token)
  return row


def spread_dataframe(df: pd.DataFrame, empty_token: str = EMPTY_VALUE) -> pd.DataFrame:
  """Standardize a DataFrame into the 34-column GridFrame layout for visibility and analysis."""
  records = df.to_dict(orient="records")
  rows = [normalize_record(rec, empty_token=empty_token) for rec in records]
  if not rows:
    return pd.DataFrame(columns=HEADERS_34)
  return pd.DataFrame(rows, columns=HEADERS_34)


@dataclass
class GridFrameAnalytics:
  """Multi-dimensional aggregation and root-cause inspection utilities over a GridFrame table."""

  data: pd.DataFrame

  def __post_init__(self) -> None:
    self.data = spread_dataframe(self.data)

  def summarize_by_dimensions(
      self,
      dimensions: Sequence[str],
      value_column: str | None = None,
  ) -> pd.DataFrame:
    """Group records across one or more dimensions (e.g., Year, Team, Rep Name, MQL Category)."""
    dims = [d for d in dimensions if d in self.data.columns]
    if not dims:
      raise ValueError("At least one valid GridFrame column must be provided in dimensions.")

    grouped = self.data.groupby(dims, dropna=False).size().reset_index(name="record_count")

    if value_column and value_column in self.data.columns:
      numeric_vals = pd.to_numeric(
          self.data[value_column].replace(EMPTY_VALUE, pd.NA),
          errors="coerce",
      )
      enriched = self.data.copy()
      enriched["_numeric_metric"] = numeric_vals
      metric_summary = (
          enriched.groupby(dims, dropna=False)["_numeric_metric"]
          .agg(total_value="sum", avg_value="mean", non_null_count="count")
          .reset_index()
      )
      grouped = grouped.merge(metric_summary, on=dims, how="left")

    return grouped

  def handoff_visibility(self) -> pd.DataFrame:
    """Summarize lead-to-meeting team bifurcation, sourcing channel, and rep/SDR coverage."""
    cols = [
        "Team",
        "Rep Name",
        "Source of Meeting (Call / Email / LinkedIn/ Text)",
        "Source (Outbound / Account Penetration / Marketing)",
        "Credit Type",
        "MQL Category",
        "MQL Source",
    ]
    return self.summarize_by_dimensions(cols)

  def period_trends(self, grain: str = "month") -> pd.DataFrame:
    """Aggregate records across time dimensions to support MoM, quarterly, and YoY comparisons."""
    key = grain.strip().lower()
    if key == "year":
      dims = ["Year", "Team", "MQL Category"]
    elif key == "quarter":
      dims = ["Year", "Meeting Completed Quarter", "Team", "MQL Category"]
    else:
      dims = ["Year", "Meeting Completed Month", "Team", "MQL Category"]
    return self.summarize_by_dimensions(dims)

  def root_cause_gaps(self, fields: Iterable[str] | None = None) -> pd.DataFrame:
    """Highlight missing or 'NA' field concentrations to diagnose data or handoff gaps."""
    target_fields = list(fields) if fields is not None else HEADERS_34
    summary_rows = []
    total = max(len(self.data), 1)
    for col in target_fields:
      if col not in self.data.columns:
        continue
      missing_count = int((self.data[col] == EMPTY_VALUE).sum())
      summary_rows.append({
          "column_name": col,
          "missing_or_na_count": missing_count,
          "missing_pct": round((missing_count / total) * 100.0, 2),
      })
    return pd.DataFrame(summary_rows).sort_values(
        by=["missing_or_na_count", "column_name"],
        ascending=[False, True],
    ).reset_index(drop=True)
