import pytest
import pandas as pd
from unittest.mock import patch
import os
import tempfile

from src.validator import validate_attendance
from src.calculator import calculate_payroll
from src.reporter import generate_reports
from src.loader import load_employees, load_attendance

@pytest.fixture
def sample_employees():
    return pd.DataFrame({
        "employee_id": [101, 102, 103],
        "employee_name": ["Alice", "Bob", "Charlie"],
        "department": ["HR", "IT", "Finance"],
        "monthly_salary": [30000, 45000, 60000]
    })

@pytest.fixture
def sample_attendance():
    return pd.DataFrame({
        "employee_id": [101, 101, 101, 102, 102, 103],
        "date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-01", "2024-01-02", "2024-01-01"],
        "status": ["P", "P", "A", "P", "A", "A"]
    })


def test_load_employees_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_employees("nonexistent.csv")

def test_load_attendance_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_attendance("nonexistent.csv")

def test_load_employees_empty_file():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write("employee_id,employee_name,department,monthly_salary\n")
        tmp_path = f.name
    try:
        with pytest.raises(ValueError):
            load_employees(tmp_path)
    finally:
        os.unlink(tmp_path)

def test_load_employees_success():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write("employee_id,employee_name,department,monthly_salary\n")
        f.write("101,Alice,HR,30000\n")
        tmp_path = f.name
    try:
        df = load_employees(tmp_path)
        assert len(df) == 1
        assert "employee_id" in df.columns
    finally:
        os.unlink(tmp_path)

def test_load_attendance_success():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write("employee_id,date,status\n")
        f.write("101,2024-01-01,P\n")
        tmp_path = f.name
    try:
        df = load_attendance(tmp_path)
        assert len(df) == 1
    finally:
        os.unlink(tmp_path)


def test_invalid_employee_rejected(sample_attendance, sample_employees):
    # Add an unknown employee_id
    invalid_row = pd.DataFrame({
        "employee_id": [999],
        "date": ["2024-01-01"],
        "status": ["P"]
    })
    attendance_with_invalid = pd.concat([sample_attendance, invalid_row], ignore_index=True)
    result = validate_attendance(attendance_with_invalid, sample_employees)
    assert 999 not in result["employee_id"].values

def test_invalid_date_ignored(sample_attendance, sample_employees):
    # Add a row with an invalid date
    invalid_row = pd.DataFrame({
        "employee_id": [101],
        "date": ["not-a-date"],
        "status": ["P"]
    })
    attendance_with_invalid = pd.concat([sample_attendance, invalid_row], ignore_index=True)
    result = validate_attendance(attendance_with_invalid, sample_employees)
    assert result["date"].isna().sum() == 0

def test_missing_attendance_columns(sample_employees):
    bad_df = pd.DataFrame({"employee_id": [101]})
    with pytest.raises(ValueError):
        validate_attendance(bad_df, sample_employees)

def test_missing_employee_id_column(sample_attendance):
    bad_employees = pd.DataFrame({"employee_name": ["Alice"]})
    with pytest.raises(ValueError):
        validate_attendance(sample_attendance, bad_employees)

def test_all_valid_records_pass(sample_attendance, sample_employees):
    result = validate_attendance(sample_attendance, sample_employees)
    assert len(result) == len(sample_attendance)


def test_attendance_count(sample_attendance, sample_employees):
    valid = validate_attendance(sample_attendance, sample_employees)
    result = calculate_payroll(valid, sample_employees)
    alice = result[result["employee_id"] == 101].iloc[0]
    assert alice["present_days"] == 2
    assert alice["absent_days"] == 1

def test_salary_deduction(sample_attendance, sample_employees):
    valid = validate_attendance(sample_attendance, sample_employees)
    result = calculate_payroll(valid, sample_employees)
    alice = result[result["employee_id"] == 101].iloc[0]
    expected_deduction = round(30000 / 30 * 1, 2)
    assert alice["deduction"] == expected_deduction

def test_final_salary_calculation(sample_attendance, sample_employees):
    valid = validate_attendance(sample_attendance, sample_employees)
    result = calculate_payroll(valid, sample_employees)
    alice = result[result["employee_id"] == 101].iloc[0]
    expected_final = round(30000 - (30000 / 30 * 1), 2)
    assert alice["final_salary"] == expected_final

def test_employee_with_no_attendance(sample_employees):
    # Employee with zero attendance records
    empty_attendance = pd.DataFrame({
        "employee_id": pd.Series([], dtype=int),
        "date": pd.Series([], dtype=str),
        "status": pd.Series([], dtype=str)
    })
    result = calculate_payroll(empty_attendance, sample_employees)
    assert result["present_days"].sum() == 0
    assert result["absent_days"].sum() == 0
    assert (result["final_salary"] == result["monthly_salary"]).all()

def test_all_present_no_deduction(sample_employees):
    attendance = pd.DataFrame({
        "employee_id": [101, 101, 101],
        "date": ["2024-01-01", "2024-01-02", "2024-01-03"],
        "status": ["P", "P", "P"]
    })
    valid = validate_attendance(attendance, sample_employees)
    result = calculate_payroll(valid, sample_employees)
    alice = result[result["employee_id"] == 101].iloc[0]
    assert alice["deduction"] == 0
    assert alice["final_salary"] == 30000


def test_reports_generated(sample_attendance, sample_employees):
    valid = validate_attendance(sample_attendance, sample_employees)
    payroll_df = calculate_payroll(valid, sample_employees)
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_reports(payroll_df, output_dir=tmpdir)
        assert os.path.exists(os.path.join(tmpdir, "payroll_report.csv"))
        assert os.path.exists(os.path.join(tmpdir, "attendance_summary.csv"))

def test_payroll_report_columns(sample_attendance, sample_employees):
    valid = validate_attendance(sample_attendance, sample_employees)
    payroll_df = calculate_payroll(valid, sample_employees)
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_reports(payroll_df, output_dir=tmpdir)
        report = pd.read_csv(os.path.join(tmpdir, "payroll_report.csv"))
        assert "final_salary" in report.columns
        assert "deduction" in report.columns

def test_attendance_summary_columns(sample_attendance, sample_employees):
    valid = validate_attendance(sample_attendance, sample_employees)
    payroll_df = calculate_payroll(valid, sample_employees)
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_reports(payroll_df, output_dir=tmpdir)
        summary = pd.read_csv(os.path.join(tmpdir, "attendance_summary.csv"))
        assert "present_days" in summary.columns
        assert "absent_days" in summary.columns