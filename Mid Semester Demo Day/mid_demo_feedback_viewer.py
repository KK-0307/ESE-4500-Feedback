#!/usr/bin/env python3

import os
import re
import sys
from collections import defaultdict
from typing import Dict, List, Any

import pandas as pd

# Column names in the Mid-Semester Demo Day Google Form sheet
TEAM_COL = "Team You Are Giving Feedback To"
RATING_COLS = [
    "How clearly did the team communicate their project goals and progress?",
    "How well did the demo convey technical depth and feasibility?",
    "How confident are you that the project is on track for final demo success?",
]
TEXT_GOOD_COL = "What did this team do particularly well?"
TEXT_IMPROVE_COL = "What areas could they improve on for the final demo?"


def find_xlsx_file(directory: str) -> str:
    """
    Find an .xlsx file in the given directory.
    Prefer one that looks like the Mid-Semester Demo Day responses.
    """
    if not os.path.isdir(directory):
        print(f"[ERROR] Directory does not exist: {directory}")
        sys.exit(1)

    candidates = [f for f in os.listdir(directory) if f.lower().endswith(".xlsx")]
    if not candidates:
        print(f"[ERROR] No .xlsx file found in {directory}")
        sys.exit(1)

    # Prefer anything with "demo" or "mid" in the name
    preferred = [
        f
        for f in candidates
        if ("demo" in f.lower()) or ("mid" in f.lower())
    ]
    fname = preferred[0] if preferred else candidates[0]
    return os.path.join(directory, fname)


def load_data(path: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(path)
    except Exception as e:
        print(f"[ERROR] Failed to read Excel file: {e}")
        sys.exit(1)

    # Basic sanity check
    for col in [TEAM_COL, *RATING_COLS, TEXT_GOOD_COL, TEXT_IMPROVE_COL]:
        if col not in df.columns:
            print(f"[ERROR] Expected column not found in sheet: '{col}'")
            sys.exit(1)

    return df


def try_parse_float(val):
    """Return float(val) or None if not numeric/empty."""
    if pd.isna(val):
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def extract_by_team(df: pd.DataFrame):
    """
    Build a mapping from numeric team id -> (label, list of evaluations).
    Each evaluation is a dict with rating col names + text feedback fields.
    """
    teams: Dict[int, str] = {}
    records: Dict[int, List[Dict[str, Any]]] = defaultdict(list)

    for _, row in df.iterrows():
        team_val = row.get(TEAM_COL)
        if pd.isna(team_val):
            continue

        team_label = str(team_val).strip()
        if not team_label:
            continue

        # Expect something like "Team 7 - ARC"
        m = re.search(r"Team\s+(\d+)", team_label)
        if not m:
            continue

        team_id = int(m.group(1))
        if team_id not in teams:
            teams[team_id] = team_label

        eval_record: Dict[str, Any] = {
            "team_label": team_label,
            TEXT_GOOD_COL: None,
            TEXT_IMPROVE_COL: None,
        }

        # Ratings
        for col in RATING_COLS:
            eval_record[col] = try_parse_float(row.get(col))

        # Text fields
        good = row.get(TEXT_GOOD_COL)
        improve = row.get(TEXT_IMPROVE_COL)

        eval_record[TEXT_GOOD_COL] = None if pd.isna(good) else str(good).strip()
        eval_record[TEXT_IMPROVE_COL] = (
            None if pd.isna(improve) else str(improve).strip()
        )

        records[team_id].append(eval_record)

    if not records:
        print(
            "[ERROR] No evaluation records found. "
            "Check that you're using the Mid-Semester Demo Day responses file."
        )
        sys.exit(1)

    return teams, records


def print_team_summary(team_id: int, team_label: str, evals: List[Dict[str, Any]]):
    print("\n" + "=" * 80)
    print(f"Mid-Semester Demo Day Peer Feedback for Team {team_id}")
    print(team_label)
    print("=" * 80 + "\n")

    # Rating summaries
    print("Rating Summary (averages out of 5.0):\n")

    for col in RATING_COLS:
        scores = [e[col] for e in evals if e.get(col) is not None]
        if not scores:
            print(f"- {col}\n    (no responses)\n")
            continue

        avg = sum(scores) / len(scores)
        print(f"- {col}")
        print(f"    Average: {avg:.2f} / 5.00  (from {len(scores)} responses)\n")

    # Free-text feedback
    print("What did this team do particularly well?\n")
    good_texts = [
        e[TEXT_GOOD_COL]
        for e in evals
        if e.get(TEXT_GOOD_COL) is not None and e.get(TEXT_GOOD_COL) != ""
    ]
    if good_texts:
        for t in good_texts:
            print(f"  - {t}")
    else:
        print("  (no written feedback)")

    print("\nWhat areas could they improve on for the final demo?\n")
    improve_texts = [
        e[TEXT_IMPROVE_COL]
        for e in evals
        if e.get(TEXT_IMPROVE_COL) is not None and e.get(TEXT_IMPROVE_COL) != ""
    ]
    if improve_texts:
        for t in improve_texts:
            print(f"  - {t}")
    else:
        print("  (no written feedback)")

    print()  # final newline


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Allow passing an explicit path: python mid_demo_feedback_viewer.py path/to/file.xlsx
    if len(sys.argv) > 1:
        xlsx_path = sys.argv[1]
    else:
        xlsx_path = find_xlsx_file(script_dir)

    print(f"\nUsing Excel file:\n  {xlsx_path}\n")

    df = load_data(xlsx_path)
    teams, records = extract_by_team(df)

    # Show available teams
    available_ids = sorted(teams.keys())
    print("Available teams:")
    for tid in available_ids:
        print(f"  {tid}: {teams[tid]}")
    print()

    while True:
        raw = input(
            "Enter a team number to view Mid-Semester Demo Day feedback (or 'q' to quit): "
        ).strip()

        if raw.lower() in {"q", "quit", "exit"}:
            print("Goodbye!")
            break

        if not raw.isdigit():
            print("Please enter a numeric team id (e.g., 7).")
            continue

        team_id = int(raw)
        if team_id not in records:
            print(f"No evaluations found for team {team_id}. Try another.")
            continue

        team_label = teams.get(team_id, f"Team {team_id}")
        evals = records[team_id]
        print_team_summary(team_id, team_label, evals)


if __name__ == "__main__":
    main()
