from pathlib import Path
import pandas as pd


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"

TRAIN_FILE = RAW_DATA / "BenchRec_cash_v1.0_train.csv"


def load_training_data(file_path: Path = TRAIN_FILE) -> pd.DataFrame:
    """
    Load the BenchRec training dataset.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Training file not found: {file_path}")

    df = pd.read_csv(file_path)
    return df


def build_match_level_reconciliation(df: pd.DataFrame, amount_tolerance: float = 1.00) -> pd.DataFrame:
    """
    Build a match-level reconciliation summary.

    This groups transactions by matchId and compares total A-side amount
    against total B-side amount.
    """

    required_columns = ["matchId", "A_id", "B_id", "A_amount", "B_amount"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    match_level = df.groupby("matchId").agg(
        a_total_amount=("A_amount", "sum"),
        b_total_amount=("B_amount", "sum"),
        a_record_count=("A_id", lambda x: x.notna().sum()),
        b_record_count=("B_id", lambda x: x.notna().sum())
    ).reset_index()

    match_level["amount_difference"] = (
        match_level["a_total_amount"] - match_level["b_total_amount"]
    )

    match_level["absolute_amount_difference"] = (
        match_level["amount_difference"].abs()
    )

    match_level["has_a_and_b_records"] = (
        (match_level["a_record_count"] > 0) &
        (match_level["b_record_count"] > 0)
    )

    match_level["amount_matches_exactly"] = (
        match_level["absolute_amount_difference"] == 0
    )

    match_level["amount_matches_close"] = (
        match_level["absolute_amount_difference"] <= amount_tolerance
    )

    match_level["reconciliation_status"] = match_level.apply(
        lambda row: "Matched"
        if row["has_a_and_b_records"] and row["amount_matches_close"]
        else "Exception",
        axis=1
    )

    return match_level


def build_summary_table(match_level: pd.DataFrame) -> pd.DataFrame:
    """
    Create a clean summary table for the reconciliation results.
    """

    summary = pd.DataFrame({
        "metric": [
            "Total match groups",
            "Groups with A and B records",
            "Valid exact amount matches",
            "Valid close amount matches",
            "Matched groups",
            "Exception groups"
        ],
        "value": [
            len(match_level),
            match_level["has_a_and_b_records"].sum(),
            (
                match_level["has_a_and_b_records"] &
                match_level["amount_matches_exactly"]
            ).sum(),
            (
                match_level["has_a_and_b_records"] &
                match_level["amount_matches_close"]
            ).sum(),
            (match_level["reconciliation_status"] == "Matched").sum(),
            (match_level["reconciliation_status"] == "Exception").sum()
        ]
    })

    return summary


def calculate_rates(match_level: pd.DataFrame) -> dict:
    """
    Calculate match rate and exception rate.
    """

    total_groups = len(match_level)
    matched_groups = (match_level["reconciliation_status"] == "Matched").sum()
    exception_groups = (match_level["reconciliation_status"] == "Exception").sum()

    match_rate = matched_groups / total_groups * 100
    exception_rate = exception_groups / total_groups * 100

    return {
        "total_match_groups": total_groups,
        "matched_groups": matched_groups,
        "exception_groups": exception_groups,
        "match_rate": match_rate,
        "exception_rate": exception_rate
    }


def save_processed_data(match_level: pd.DataFrame) -> Path:
    """
    Save the match-level reconciliation results.
    """

    PROCESSED_DATA.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DATA / "match_level_reconciliation_summary.csv"
    match_level.to_csv(output_path, index=False)

    return output_path


def main():
    """
    Run the full reconciliation workflow.
    """

    print("Loading training data...")
    train_df = load_training_data()

    print("Building match-level reconciliation...")
    match_level = build_match_level_reconciliation(train_df)

    print("\nReconciliation Summary:")
    summary = build_summary_table(match_level)
    print(summary.to_string(index=False))

    print("\nReconciliation Rates:")
    rates = calculate_rates(match_level)

    print(f"Total match groups: {rates['total_match_groups']}")
    print(f"Matched groups: {rates['matched_groups']}")
    print(f"Exception groups: {rates['exception_groups']}")
    print(f"Match rate: {rates['match_rate']:.2f}%")
    print(f"Exception rate: {rates['exception_rate']:.2f}%")

    output_path = save_processed_data(match_level)

    print("\nProcessed file saved to:")
    print(output_path)


if __name__ == "__main__":
    main()