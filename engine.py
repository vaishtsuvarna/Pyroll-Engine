import logging
from src.loader import load_attendance, load_employees
from src.validator import validate_attendance
from src.calculator import calculate_payroll
from src.reporter import generate_reports

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("loggings.log")
    ]
)

logger = logging.getLogger(__name__)

def main():
    print("Payroll Engine started")

    try:
        employees_df = load_employees("data/employees.csv")
        attendance_df = load_attendance("data/attendance.csv")
        valid_attendance = validate_attendance(attendance_df, employees_df)
        payroll_df = calculate_payroll(valid_attendance, employees_df)
        generate_reports(payroll_df)

        print("Payroll Engine completed successfully! ")
        print("Reports generated in the 'output' folder.")
        logger.info("Payroll engine completed successfully.")

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        print(f"Error: File not found — {e}")

    except ValueError as e:
        logger.error(f"Data error: {e}")
        print(f"Error: Invalid data — {e}")

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"Unexpected error occurred: {e}")

if __name__ == "__main__":
    main()