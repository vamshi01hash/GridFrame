import argparse
import os
import sys
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run the GridFrame multi-dimensional funnel and revenue analytics workflow."
    )
    parser.add_argument(
        "--workbook",
        required=True,
        help="Path to the target CSV or XLSX data sheet.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional maximum number of rows to evaluate in this run.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate paths, environment, and row counts without running automation.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    script_dir = Path(__file__).resolve().parent
    core_script = script_dir / "gridframe_core.py"

    workbook_path = Path(args.workbook)
    if not workbook_path.exists():
        print(f"[Error] Target workbook not found at: {workbook_path}")
        sys.exit(1)

    if not os.environ.get("GEMINI_API_KEY"):
        print("[Warning] GEMINI_API_KEY is not set in the current environment.")

    if args.dry_run:
        import pandas as pd

        if workbook_path.suffix.lower() == ".csv":
            df = pd.read_csv(workbook_path, dtype=str, keep_default_na=False)
        else:
            df = pd.read_excel(workbook_path, dtype=str).fillna("")

        print("[Dry Run] Configuration check passed.")
        print(f"  Core Script : {core_script} (present={core_script.exists()})")
        print(f"  Workbook    : {workbook_path}")
        print(f"  Total Rows  : {len(df)}")
        print(f"  Columns     : {len(df.columns)}")
        if args.limit:
            print(f"  Row Limit   : {args.limit}")
        return

    if not core_script.exists():
        print(f"[Error] Core script not found at: {core_script}")
        sys.exit(1)

    import gridframe_core as audit_mod

    audit_mod.WORKBOOK_PATH = str(workbook_path)

    if args.limit is not None and args.limit > 0:
        original_process_batch = audit_mod.process_batch

        def limited_process_batch(target_rows, wb, ws, path, sheet_header_to_col, client, win):
            return original_process_batch(
                target_rows[: args.limit], wb, ws, path, sheet_header_to_col, client, win
            )

        audit_mod.process_batch = limited_process_batch

    audit_mod.run_34col_audit()


if __name__ == "__main__":
    main()
