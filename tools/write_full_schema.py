"""Write database/schema.sql from seed_data (run from repo root: python tools/write_full_schema.py)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from seed_data import APPLICATIONS, COMPANIES, JOBS, STUDENTS  # noqa: E402


def esc(s: str) -> str:
    return s.replace("'", "''")


def main() -> None:
    out: list[str] = []
    out.append(
        """-- Placement Tracking System — schema + sample data (no ADMIN table)
-- Run: mysql -u root -p < database/schema.sql

CREATE DATABASE IF NOT EXISTS placement_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE placement_db;

DROP TABLE IF EXISTS application;
DROP TABLE IF EXISTS job;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS company;

CREATE TABLE company (
  company_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  location VARCHAR(120) NOT NULL,
  website_url VARCHAR(255),
  industry_type VARCHAR(80) NOT NULL
);

CREATE TABLE student (
  student_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20),
  branch VARCHAR(60) NOT NULL,
  cgpa DECIMAL(3,2) NOT NULL,
  password VARCHAR(255) NOT NULL
);

CREATE TABLE job (
  job_id INT AUTO_INCREMENT PRIMARY KEY,
  company_id INT NOT NULL,
  role VARCHAR(120) NOT NULL,
  package_amount DECIMAL(12,2) NOT NULL,
  min_cgpa DECIMAL(3,2) NOT NULL,
  deadline_date DATE NOT NULL,
  posted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_job_company FOREIGN KEY (company_id) REFERENCES company(company_id)
    ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE application (
  application_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  job_id INT NOT NULL,
  status VARCHAR(40) NOT NULL DEFAULT 'Applied',
  applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  resume_link VARCHAR(500),
  CONSTRAINT fk_app_student FOREIGN KEY (student_id) REFERENCES student(student_id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_app_job FOREIGN KEY (job_id) REFERENCES job(job_id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  UNIQUE KEY uq_student_job (student_id, job_id)
);

"""
    )

    c_rows = ",\n".join(
        f"  ('{esc(a)}','{esc(b)}','{esc(c)}','{esc(d)}')" for a, b, c, d in COMPANIES
    )
    out.append("INSERT INTO company (name, location, website_url, industry_type) VALUES\n" + c_rows + ";\n\n")

    s_rows = ",\n".join(
        f"  ('{esc(n)}','{esc(e)}','{esc(p)}','{esc(b)}',{cgpa:.2f},'{esc(pw)}')"
        for n, e, p, b, cgpa, pw in STUDENTS
    )
    out.append(
        "INSERT INTO student (name, email, phone, branch, cgpa, password) VALUES\n" + s_rows + ";\n\n"
    )

    j_rows = ",\n".join(
        f"  ({cid},'{esc(role)}',{pkg:.2f},{mcg:.2f},'{dd}','{pa}')"
        for cid, role, pkg, mcg, dd, pa in JOBS
    )
    out.append(
        "INSERT INTO job (company_id, role, package_amount, min_cgpa, deadline_date, posted_at) VALUES\n"
        + j_rows
        + ";\n\n"
    )

    a_rows = ",\n".join(
        f"  ({s},{j},'{esc(st)}','{ap}','{esc(lk)}')" for s, j, st, ap, lk in APPLICATIONS
    )
    out.append(
        "INSERT INTO application (student_id, job_id, status, applied_at, resume_link) VALUES\n"
        + a_rows
        + ";\n"
    )

    path = ROOT / "database" / "schema.sql"
    path.write_text("".join(out), encoding="utf-8")
    print("Wrote", path)


if __name__ == "__main__":
    main()
