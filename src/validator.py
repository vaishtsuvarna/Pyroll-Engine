import pandas as pd
import logging

logger = logging.getLogger(__name__)

def validate_attendance(attendance_df, employees_df):
    # Column checks
    required_attendance_cols = {"employee_id", "date", "status"}
    missing_cols = required_attendance_cols - set(attendance_df.columns)
    if missing_cols:
        logger.error(f"Missing columns in attendance data: {missing_cols}")
        raise ValueError(f"Missing columns in attendance data: {missing_cols}")

    if "employee_id" not in employees_df.columns:
        raise ValueError("Missing 'employee_id' column in employees data.")

    initial_count = len(attendance_df)

    valid_df = attendance_df[attendance_df["employee_id"].isin(employees_df["employee_id"])]
    rejected_employees = initial_count - len(valid_df)
    if rejected_employees:
        logger.warning(f"{rejected_employees} record(s) rejected — unknown employee_id.")

    
    valid_df = valid_df.copy()
    valid_df["date"] = pd.to_datetime(valid_df["date"], errors="coerce")
    rejected_dates = valid_df["date"].isna().sum()
    if rejected_dates:
        logger.warning(f"{rejected_dates} record(s) rejected — invalid date.")
    valid_df = valid_df.dropna(subset=["date"])

    logger.info(f"Validation complete. {len(valid_df)}/{initial_count} records passed.")
    return valid_df