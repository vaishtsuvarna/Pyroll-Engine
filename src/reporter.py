import os
import logging

logger = logging.getLogger(__name__)

def generate_reports(payroll_df, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)

    payroll_path = os.path.join(output_dir, "payroll_report.csv")
    payroll_df.to_csv(payroll_path, index=False)
    logger.info(f"Payroll report saved to {payroll_path}")

    attendance_summary = payroll_df[["employee_id", "employee_name", "present_days", "absent_days"]]
    summary_path = os.path.join(output_dir, "attendance_summary.csv")
    attendance_summary.to_csv(summary_path, index=False)
    logger.info(f"Attendance summary saved to {summary_path}")