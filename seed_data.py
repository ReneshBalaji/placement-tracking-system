"""Shared sample data for Placement Tracking (companies, students, jobs, applications)."""

from __future__ import annotations

# (name, location, website_url, industry_type)
COMPANIES: list[tuple[str, str, str, str]] = [
    ("TechNova Labs", "Bengaluru", "https://technova.example.com", "Software"),
    ("FinEdge Analytics", "Mumbai", "https://finedge.example.com", "Finance"),
    ("CloudMesh Systems", "Hyderabad", "https://cloudmesh.example.com", "Cloud / IT"),
    ("GreenGrid Energy", "Pune", "https://greengrid.example.com", "Energy"),
    ("MediCore Healthtech", "Chennai", "https://medicore.example.com", "Healthcare"),
    ("AutoForge Motors", "Pune", "https://autoforge.example.com", "Automotive"),
    ("RetailOne", "Delhi NCR", "https://retailone.example.com", "Retail"),
    ("DataWeave AI", "Bengaluru", "https://dataweave.example.com", "Software"),
    ("SkyLink Telecom", "Gurgaon", "https://skylink.example.com", "Telecom"),
    ("BuildRight Infra", "Kolkata", "https://buildright.example.com", "Infrastructure"),
    ("AgriNext Foods", "Nagpur", "https://agrinext.example.com", "Agri / FMCG"),
    ("Oceanic Shipping", "Mumbai", "https://oceanic.example.com", "Logistics"),
]

# (name, email, phone, branch, cgpa, password)
STUDENTS: list[tuple[str, str, str, str, float, str]] = [
    ("Ananya Sharma", "ananya.s@campus.edu", "9876500101", "CSE", 8.75, "h1"),
    ("Rohan Mehta", "rohan.m@campus.edu", "9876500102", "CSE", 9.10, "h2"),
    ("Priya Nair", "priya.n@campus.edu", "9876500103", "ECE", 8.40, "h3"),
    ("Vikram Singh", "vikram.s@campus.edu", "9876500104", "ME", 7.95, "h4"),
    ("Sneha Patel", "sneha.p@campus.edu", "9876500105", "IT", 8.90, "h5"),
    ("Arjun Iyer", "arjun.i@campus.edu", "9876500106", "CSE", 8.20, "h6"),
    ("Kavya Reddy", "kavya.r@campus.edu", "9876500107", "ECE", 8.65, "h7"),
    ("Dev Malhotra", "dev.m@campus.edu", "9876500108", "CSE", 7.55, "h8"),
    ("Neha Kapoor", "neha.k@campus.edu", "9876500109", "IT", 8.05, "h9"),
    ("Sameer Khan", "sameer.k@campus.edu", "9876500110", "EEE", 7.80, "h10"),
    ("Ishita Bose", "ishita.b@campus.edu", "9876500111", "CSE", 9.00, "h11"),
    ("Manish Gupta", "manish.g@campus.edu", "9876500112", "ME", 7.30, "h12"),
    ("Ritika Sen", "ritika.s@campus.edu", "9876500113", "ECE", 8.50, "h13"),
    ("Harsh Verma", "harsh.v@campus.edu", "9876500114", "CSE", 8.10, "h14"),
    ("Pooja Das", "pooja.d@campus.edu", "9876500115", "IT", 8.35, "h15"),
    ("Aditya Pillai", "aditya.p@campus.edu", "9876500116", "CSE", 7.90, "h16"),
    ("Shruti Menon", "shruti.m@campus.edu", "9876500117", "ECE", 8.75, "h17"),
    ("Nikhil Joshi", "nikhil.j@campus.edu", "9876500118", "CE", 7.65, "h18"),
    ("Meera Krishnan", "meera.k@campus.edu", "9876500119", "CSE", 9.20, "h19"),
    ("Varun Saxena", "varun.s@campus.edu", "9876500120", "IT", 7.45, "h20"),
    ("Tanvi Shah", "tanvi.s@campus.edu", "9876500121", "ECE", 8.00, "h21"),
    ("Karan Bhatt", "karan.b@campus.edu", "9876500122", "ME", 8.25, "h22"),
    ("Divya Anand", "divya.a@campus.edu", "9876500123", "CSE", 8.55, "h23"),
    ("Rahul Thomas", "rahul.t@campus.edu", "9876500124", "EEE", 7.70, "h24"),
    ("Sanya Khanna", "sanya.k@campus.edu", "9876500125", "CSE", 8.85, "h25"),
    ("Omkar Desai", "omkar.d@campus.edu", "9876500126", "IT", 7.95, "h26"),
    ("Lavanya Rao", "lavanya.r@campus.edu", "9876500127", "ECE", 8.30, "h27"),
    ("Yash Agarwal", "yash.a@campus.edu", "9876500128", "CSE", 7.85, "h28"),
]

# (company_id, role, package_amount, min_cgpa, deadline_date, posted_at)
JOBS: list[tuple[int, str, float, float, str, str]] = [
    (1, "Software Engineer Intern", 600000, 7.5, "2026-05-15", "2026-03-01 10:00:00"),
    (1, "Backend Developer", 1200000, 8.0, "2026-05-20", "2026-03-05 14:30:00"),
    (1, "Frontend Engineer", 950000, 7.8, "2026-05-18", "2026-03-06 09:00:00"),
    (2, "Data Analyst", 900000, 7.0, "2026-05-10", "2026-03-02 09:00:00"),
    (2, "Risk Analyst Trainee", 750000, 7.5, "2026-05-12", "2026-03-10 16:00:00"),
    (2, "Quant Research Intern", 1100000, 8.2, "2026-05-22", "2026-03-11 11:00:00"),
    (3, "DevOps Engineer", 1100000, 8.5, "2026-05-25", "2026-03-08 11:00:00"),
    (3, "Cloud Support Associate", 650000, 7.0, "2026-05-18", "2026-03-12 10:15:00"),
    (3, "SRE Intern", 980000, 8.0, "2026-05-19", "2026-03-13 14:00:00"),
    (4, "Graduate Engineer Trainee", 720000, 7.2, "2026-05-14", "2026-03-03 10:00:00"),
    (4, "SCADA Systems Intern", 680000, 7.0, "2026-05-16", "2026-03-04 12:00:00"),
    (5, "Healthcare Data Intern", 700000, 7.4, "2026-05-21", "2026-03-07 09:30:00"),
    (5, "Product Analyst", 880000, 7.8, "2026-05-23", "2026-03-09 15:00:00"),
    (6, "Manufacturing Engineer", 780000, 7.3, "2026-05-17", "2026-03-10 10:00:00"),
    (6, "Quality Analyst", 690000, 7.1, "2026-05-20", "2026-03-11 13:00:00"),
    (7, "Business Analyst", 820000, 7.6, "2026-05-24", "2026-03-12 10:00:00"),
    (7, "Supply Chain Intern", 640000, 6.9, "2026-05-13", "2026-03-05 11:00:00"),
    (8, "ML Engineer Intern", 1300000, 8.5, "2026-05-28", "2026-03-14 10:00:00"),
    (8, "Data Engineer", 1150000, 8.1, "2026-05-26", "2026-03-15 09:00:00"),
    (8, "NLP Research Intern", 1250000, 8.6, "2026-05-30", "2026-03-16 14:00:00"),
    (9, "Network Engineer Trainee", 760000, 7.4, "2026-05-19", "2026-03-08 12:00:00"),
    (9, "RF Engineer Intern", 710000, 7.2, "2026-05-21", "2026-03-09 10:30:00"),
    (10, "Site Engineer", 730000, 7.0, "2026-05-15", "2026-03-06 08:00:00"),
    (10, "Project Coordinator", 670000, 6.8, "2026-05-18", "2026-03-07 16:00:00"),
    (11, "Operations Executive", 620000, 6.9, "2026-05-12", "2026-03-04 10:00:00"),
    (11, "Sales Analyst", 700000, 7.3, "2026-05-22", "2026-03-10 11:00:00"),
    (12, "Shipping Analyst", 690000, 7.0, "2026-05-16", "2026-03-05 09:00:00"),
    (12, "Logistics Intern", 610000, 6.8, "2026-05-14", "2026-03-06 13:00:00"),
    (1, "Security Engineer", 1050000, 8.2, "2026-05-27", "2026-03-17 10:00:00"),
    (2, "Portfolio Analyst", 920000, 7.7, "2026-05-25", "2026-03-18 09:00:00"),
    (3, "Kubernetes Intern", 1020000, 8.3, "2026-05-29", "2026-03-19 11:00:00"),
    (4, "Renewables Analyst", 740000, 7.2, "2026-05-20", "2026-03-08 10:00:00"),
    (5, "Clinical Ops Intern", 710000, 7.1, "2026-05-23", "2026-03-09 14:00:00"),
    (6, "Automation Engineer", 800000, 7.6, "2026-05-24", "2026-03-10 12:00:00"),
    (7, "Category Manager Trainee", 790000, 7.5, "2026-05-26", "2026-03-11 10:00:00"),
    (8, "Computer Vision Intern", 1280000, 8.4, "2026-05-31", "2026-03-20 09:00:00"),
    (9, "5G Test Engineer", 850000, 7.8, "2026-05-27", "2026-03-12 15:00:00"),
    (10, "Structural Analyst", 720000, 7.1, "2026-05-19", "2026-03-07 10:00:00"),
    (11, "Cold Chain Analyst", 660000, 7.0, "2026-05-17", "2026-03-08 11:00:00"),
    (12, "Freight Operations", 630000, 6.9, "2026-05-15", "2026-03-06 09:00:00"),
]

STATUSES = [
    "Applied",
    "Shortlisted",
    "Interview Scheduled",
    "Offer",
    "Rejected",
    "Withdrawn",
]


def build_applications() -> list[tuple[int, int, str, str, str]]:
    """Build 92 unique (student, job) applications with varied statuses."""
    pairs: list[tuple[int, int, str, str, str]] = []
    n_st = len(STUDENTS)
    n_j = len(JOBS)
    t = 0
    for s in range(1, n_st + 1):
        for j in range(1, n_j + 1):
            if len(pairs) >= 92:
                return pairs
            st = STATUSES[t % len(STATUSES)]
            day = 10 + (t % 18)
            hour = 9 + (t % 8)
            minute = (t * 11) % 60
            applied = f"2026-03-{day:02d} {hour:02d}:{minute:02d}:00"
            link = f"https://storage.example.com/resumes/s{s}_j{j}.pdf"
            pairs.append((s, j, st, applied, link))
            t += 1
    return pairs


APPLICATIONS: list[tuple[int, int, str, str, str]] = build_applications()
