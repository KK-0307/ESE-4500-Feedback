#!/usr/bin/env python3

import os
import re
import sys
from collections import defaultdict
import pandas as pd

# We will look for the .xlsx file in the same folder as this script.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

TEAM_PREFIX = "Team Number You are Evaluating"
SCORE_PREFIX = "Did you find the Problem Statement easy to understand"
TECH_PREFIX = "Technical feasibility, challenges, and possible roadblocks for the team’s proposed solution"
FEED_PREFIX = "Please write your short and constructive feedback for the team"


def find_xlsx_file(directory: str) -> str:
    """
    Find the first .xlsx file in the directory, preferring one
    that looks like the Pair Presentations responses.
    """
    if not os.path.isdir(directory):
        print(f"[ERROR] Directory does not exist: {directory}")
        sys.exit(1)

    candidates = [f for f in os.listdir(directory) if f.lower().endswith(".xlsx")]
    if not candidates:
        print(f"[ERROR] No .xlsx file found in {directory}")
        sys.exit(1)

    # Prefer anything with "pair" in the name if multiple xlsx files exist
    preferred = [f for f in candidates if "pair" in f.lower()]
    fname = preferred[0] if preferred else candidates[0]
    return os.path.join(directory, fname)


def load_data(path: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(path)
    except Exception as e:
        print(f"[ERROR] Failed to read Excel file: {e}")
        sys.exit(1)
    return df


def extract_evaluations(df: pd.DataFrame):
    """
    Flatten the wide Google Form format into per-team evaluation records.

    Returns:
      teams: dict[int, str] mapping team number -> canonical label
      records: dict[int, list[dict]] mapping team number -> list of eval dicts
    """
    # Find which "(1)", "(2)", "(3)", "(4)" indices exist
    eval_indices = []
    for col in df.columns:
        if col.startswith(TEAM_PREFIX):
            m = re.search(r"\((\d+)\)", col)
            if m:
                idx = int(m.group(1))
                if idx not in eval_indices:
                    eval_indices.append(idx)
    eval_indices = sorted(eval_indices)

    if not eval_indices:
        print("[ERROR] Could not find any 'Team Number You are Evaluating (n)' columns.")
        sys.exit(1)

    teams = {}  # numeric_team_id -> label like "Team 7 - ARC"
    records = defaultdict(list)

    for _, row in df.iterrows():
        for idx in eval_indices:
            team_col = f"{TEAM_PREFIX} ({idx})"
            score_col = f"{SCORE_PREFIX} ({idx})"
            tech_col = f"{TECH_PREFIX} ({idx})"
            feed_col = f"{FEED_PREFIX} ({idx})"

            if team_col not in df.columns:
                continue

            team_val = row.get(team_col)
            if pd.isna(team_val):
                continue

            team_label = str(team_val).strip()
            if not team_label or team_label.lower().startswith("no team"):
                continue

            # Extract numeric team id from "Team 7 - ARC" / "Team 15- CrissCross"
            m = re.search(r"Team\s+(\d+)", team_label)
            if not m:
                continue

            team_id = int(m.group(1))
            if team_id not in teams:
                teams[team_id] = team_label

            score_val = row.get(score_col)
            tech_text = row.get(tech_col)
            feed_text = row.get(feed_col)

            rec = {
                "team_label": team_label,
                "score": None if pd.isna(score_val) else float(score_val),
                "tech": None if pd.isna(tech_text) else str(tech_text).strip(),
                "feedback": None if pd.isna(feed_text) else str(feed_text).strip(),
            }
            records[team_id].append(rec)

    if not records:
        print("[ERROR] No evaluation records were found. "
              "Check that you're using the Pair Presentations responses file.")
        sys.exit(1)

    return teams, records


def print_team_summary(team_id, team_label, evals):
    print("\n" + "=" * 80)
    print(f"Pair Presentation Feedback for Team {team_id}")
    print(team_label)
    print("=" * 80 + "\n")

    # Score summary
    scores = [r["score"] for r in evals if r["score"] is not None]
    if scores:
        avg = sum(scores) / len(scores)
        print(
            f"Problem Statement Clarity Score (average): "
            f"{avg:.2f} / 5.00  (from {len(scores)} evaluations)\n"
        )
    else:
        print("No numeric scores found for this team.\n")

    # Detailed evaluations
    for i, r in enumerate(evals, start=1):
        print(f"Evaluation {i}:")
        if r["score"] is not None:
            print(f"  - Problem Statement easy to understand (score): {r['score']:.0f}")

        if r["tech"]:
            print("  - Technical feasibility / challenges feedback:")
            print(f"      {r['tech']}")

        if r["feedback"]:
            print("  - General constructive feedback:")
            print(f"      {r['feedback']}")

        print()  # blank line between evaluations


def main():
    # Use explicit file path if passed, otherwise auto-detect from script folder
    if len(sys.argv) > 1:
        xlsx_path = sys.argv[1]
    else:
        xlsx_path = find_xlsx_file(SCRIPT_DIR)

    print(f"\nUsing Excel file:\n  {xlsx_path}\n")

    df = load_data(xlsx_path)
    teams, records = extract_evaluations(df)

    # Show available teams
    available_ids = sorted(teams.keys())
    print("Available teams:")
    for tid in available_ids:
        print(f"  {tid}: {teams[tid]}")
    print()

    while True:
        raw = input(
            "Enter a team number to view pair presentation feedback (or 'q' to quit): "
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
