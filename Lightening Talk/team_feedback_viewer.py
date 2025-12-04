#!/usr/bin/env python3

import sys
import os
import pandas as pd

# Automatically detect the default folder:
DEFAULT_DIR = os.path.expanduser("~/Downloads/ESE 4500 Feedback/Lightening Talk")

TEAM_COL = "Team Number you are evaluating"


def find_xlsx_file(directory: str):
    """
    Finds the first .xlsx file inside the provided directory.
    """
    if not os.path.exists(directory):
        print(f"\n[ERROR] Directory does not exist:\n{directory}")
        sys.exit(1)

    for f in os.listdir(directory):
        if f.endswith(".xlsx"):
            return os.path.join(directory, f)

    print(f"\n[ERROR] No .xlsx file found in:\n{directory}")
    sys.exit(1)


def load_data(file_path: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"\n[ERROR] Failed to read Excel file: {e}")
        sys.exit(1)

    if TEAM_COL not in df.columns:
        print(f"\n[ERROR] Expected column '{TEAM_COL}' does not exist in the sheet.")
        sys.exit(1)

    return df


def get_question_columns(df: pd.DataFrame):
    """
    Google Form free-response questions typically start with 'What'.
    """
    question_cols = [c for c in df.columns if c.startswith("What")]

    if not question_cols:
        print("\n[ERROR] No free-response feedback columns found (no questions start with 'What').")
        sys.exit(1)

    return question_cols


def get_feedback_for_team(df: pd.DataFrame, team_number: int, question_cols):
    subset = df[df[TEAM_COL] == team_number]

    if subset.empty:
        return None

    feedback = {}
    for col in question_cols:
        responses = []

        for raw in subset[col].dropna():
            text = str(raw).strip()
            if text and text not in ["-", "N/A", "NA", "na"]:
                responses.append(text)

        feedback[col] = responses

    return feedback


def print_feedback(team_number: int, feedback: dict):
    print("\n" + "=" * 80)
    print(f"Peer Feedback for Team {team_number}")
    print("=" * 80 + "\n")

    for question, responses in feedback.items():
        print(f"{question}:")
        if not responses:
            print("  (No responses)\n")
            continue

        for resp in responses:
            print(f"  - {resp}")
        print()


def main():
    print("\nSearching for .xlsx file in:")
    print(DEFAULT_DIR)

    file_path = find_xlsx_file(DEFAULT_DIR)
    print(f"\nLoaded file:\n{file_path}")

    df = load_data(file_path)
    question_cols = get_question_columns(df)

    # Show available team numbers
    teams = sorted(df[TEAM_COL].dropna().unique())
    print("\nAvailable team numbers:", ", ".join(str(int(t)) for t in teams))

    while True:
        raw = input("\nEnter a team number to view feedback (or 'q' to quit): ").strip()

        if raw.lower() in {"q", "quit"}:
            print("Goodbye!")
            break

        if not raw.isdigit():
            print("Please enter a valid integer.")
            continue

        team_number = int(raw)
        feedback = get_feedback_for_team(df, team_number, question_cols)

        if feedback is None:
            print(f"No feedback found for team {team_number}. Try another.")
            continue

        print_feedback(team_number, feedback)


if __name__ == "__main__":
    main()
