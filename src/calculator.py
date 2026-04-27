import pandas as pd
import logging

logger = logging.getLogger(__name__)

def calculate_payroll(attendance_df, employees_df):
    # Ensure salary is numeric
    employees_df = employees_df.copy()
    employees_df["monthly_salary"] = pd.to_numeric(employees_df["monthly_salary"], errors="coerce")

    present_days = (
    attendance_df[attendance_df["status"] == "P"]
    .groupby("employee_id")
    .size()
    .rename("present_days")
    )
    absent_days = (
        attendance_df[attendance_df["status"] == "A"]
        .groupby("employee_id")
        .size()
        .rename("absent_days")
    )

    payroll_df = pd.merge(employees_df, present_days, left_on="employee_id", right_index=True, how="left")
    payroll_df = pd.merge(payroll_df, absent_days, left_on="employee_id", right_index=True, how="left")

    payroll_df["present_days"] = payroll_df["present_days"].fillna(0).astype(int)
    payroll_df["absent_days"] = payroll_df["absent_days"].fillna(0).astype(int)

    payroll_df["deduction"] = payroll_df["absent_days"] * (payroll_df["monthly_salary"] / 30)
    payroll_df["final_salary"] = payroll_df["monthly_salary"] - payroll_df["deduction"]

    payroll_df["deduction"] = payroll_df["deduction"].round(2)
    payroll_df["final_salary"] = payroll_df["final_salary"].round(2)

    logger.info(f"Payroll calculated for {len(payroll_df)} employees.")

    return payroll_df[["employee_id", "employee_name", "department", "monthly_salary", "present_days", "absent_days", "deduction", "final_salary"]]