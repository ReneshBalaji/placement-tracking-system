"""
Placement Tracking mini project.

Simple local app for campus placement records with:
- Student mode (read + apply)
- Admin mode (add/edit/delete)
"""

from __future__ import annotations

import sqlite3
import secrets
from pathlib import Path
from urllib.parse import parse_qs, urlencode
from wsgiref.simple_server import make_server

from seed_data import APPLICATIONS, COMPANIES, JOBS, STATUSES, STUDENTS

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "database" / "placement.sqlite"
WEB = ROOT / "web"
ASSETS_DIR = WEB / "assets"
CSS_PATH = ASSETS_DIR / "style.css"
JS_PATH = ASSETS_DIR / "app.js"

SCHEMA_VERSION = 3

TABLES = [
    ("company", "Companies"),
    ("student", "Students"),
    ("job", "Jobs"),
    ("application", "Applications"),
]
TABLE_LABEL = dict(TABLES)

PK_COL = {
    "company": "company_id",
    "student": "student_id",
    "job": "job_id",
    "application": "application_id",
}

EDITABLE_COLS = {
    "company": ["name", "location", "website_url", "industry_type"],
    "student": ["name", "email", "phone", "branch", "cgpa", "password"],
    "job": ["company_id", "role", "package_amount", "min_cgpa", "deadline_date", "posted_at"],
    "application": ["student_id", "job_id", "status", "applied_at", "resume_link"],
}

VIEW_ACCESS = {
    "student": ["company", "job", "application"],
    "admin": ["company", "student", "job", "application"],
}

STUDENT_CTX_KEYS = ["stu_id", "stu_email", "stu_cgpa", "stu_name", "stu_branch"]
SESSIONS: dict[str, dict[str, str]] = {}
FAKE_STUDENTS = {
    "ananya": "ananya.s@campus.edu",
    "rohan": "rohan.m@campus.edu",
    "sneha": "sneha.p@campus.edu",
    "meera": "meera.k@campus.edu",
}


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def _drop_all(c: sqlite3.Connection) -> None:
    c.executescript(
        """
        DROP TABLE IF EXISTS application;
        DROP TABLE IF EXISTS job;
        DROP TABLE IF EXISTS student;
        DROP TABLE IF EXISTS company;
        """
    )


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _conn() as c:
        ver = c.execute("PRAGMA user_version").fetchone()[0]
        if ver < SCHEMA_VERSION:
            _drop_all(c)
            c.executescript(
                """
                CREATE TABLE company (
                  company_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  location TEXT NOT NULL,
                  website_url TEXT,
                  industry_type TEXT NOT NULL
                );
                CREATE TABLE student (
                  student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  email TEXT NOT NULL UNIQUE,
                  phone TEXT,
                  branch TEXT NOT NULL,
                  cgpa REAL NOT NULL,
                  password TEXT NOT NULL
                );
                CREATE TABLE job (
                  job_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  company_id INTEGER NOT NULL,
                  role TEXT NOT NULL,
                  package_amount REAL NOT NULL,
                  min_cgpa REAL NOT NULL,
                  deadline_date TEXT NOT NULL,
                  posted_at TEXT NOT NULL DEFAULT (datetime('now')),
                  FOREIGN KEY (company_id) REFERENCES company(company_id)
                    ON DELETE CASCADE ON UPDATE CASCADE
                );
                CREATE TABLE application (
                  application_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER NOT NULL,
                  job_id INTEGER NOT NULL,
                  status TEXT NOT NULL DEFAULT 'Applied',
                  applied_at TEXT NOT NULL DEFAULT (datetime('now')),
                  resume_link TEXT,
                  FOREIGN KEY (student_id) REFERENCES student(student_id)
                    ON DELETE CASCADE ON UPDATE CASCADE,
                  FOREIGN KEY (job_id) REFERENCES job(job_id)
                    ON DELETE CASCADE ON UPDATE CASCADE,
                  UNIQUE (student_id, job_id)
                );
                """
            )
            c.executemany(
                "INSERT INTO company (name, location, website_url, industry_type) VALUES (?,?,?,?)",
                COMPANIES,
            )
            c.executemany(
                "INSERT INTO student (name, email, phone, branch, cgpa, password) VALUES (?,?,?,?,?,?)",
                STUDENTS,
            )
            c.executemany(
                "INSERT INTO job (company_id, role, package_amount, min_cgpa, deadline_date, posted_at) VALUES (?,?,?,?,?,?)",
                JOBS,
            )
            c.executemany(
                "INSERT INTO application (student_id, job_id, status, applied_at, resume_link) VALUES (?,?,?,?,?)",
                APPLICATIONS,
            )
            c.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _get(d: dict[str, list[str]], key: str, default: str = "") -> str:
    return (d.get(key) or [default])[0]


def _view(raw: dict[str, list[str]]) -> str:
    v = _get(raw, "view", "open")
    return v if v in VIEW_ACCESS else "open"


def _is_num_col(col: str) -> bool:
    return col in {"company_id", "student_id", "job_id", "application_id", "cgpa", "package_amount", "min_cgpa"}


def _badge_class(status: str) -> str:
    return {
        "Applied": "badge-applied",
        "Shortlisted": "badge-shortlisted",
        "Interview Scheduled": "badge-interview",
        "Offer": "badge-offer",
        "Rejected": "badge-rejected",
        "Withdrawn": "badge-withdrawn",
    }.get(status, "badge-applied")


def _qs(table: str, view: str, extra: dict[str, str] | None = None) -> str:
    p = {"table": table, "view": view}
    if extra:
        p.update({k: v for k, v in extra.items() if v != ""})
    return urlencode(p)


def _student_context(raw: dict[str, list[str]], c: sqlite3.Connection) -> dict[str, str]:
    ctx = {k: _get(raw, k) for k in STUDENT_CTX_KEYS}
    row = None
    if ctx["stu_id"].isdigit():
        row = c.execute(
            "SELECT student_id, name, email, branch, cgpa FROM student WHERE student_id = ?",
            (int(ctx["stu_id"]),),
        ).fetchone()
    elif ctx["stu_email"]:
        row = c.execute(
            "SELECT student_id, name, email, branch, cgpa FROM student WHERE email = ?",
            (ctx["stu_email"],),
        ).fetchone()

    if row is not None:
        ctx["stu_id"] = str(row["student_id"])
        ctx["stu_name"] = str(row["name"])
        ctx["stu_email"] = str(row["email"])
        ctx["stu_branch"] = str(row["branch"])
        if not ctx["stu_cgpa"]:
            ctx["stu_cgpa"] = str(row["cgpa"])
    return ctx


def _parse_post(environ) -> dict[str, list[str]]:
    try:
        n = int(environ.get("CONTENT_LENGTH", "0") or "0")
    except ValueError:
        n = 0
    raw = environ["wsgi.input"].read(n).decode("utf-8") if n > 0 else ""
    return parse_qs(raw)


def _cookie_sid(environ) -> str:
    cookie = environ.get("HTTP_COOKIE", "")
    for part in cookie.split(";"):
        p = part.strip()
        if p.startswith("sid="):
            return p[4:]
    return ""


def _set_cookie(headers: list[tuple[str, str]], sid: str) -> None:
    headers.append(("Set-Cookie", f"sid={sid}; Path=/; HttpOnly; SameSite=Lax"))


def _clear_cookie(headers: list[tuple[str, str]]) -> None:
    headers.append(("Set-Cookie", "sid=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"))


def _login_page(msg: str = "") -> str:
    note = f"<p class='msg error'>{_esc(msg)}</p>" if msg else ""
    return f"""<!doctype html>
<html lang='en'>
<head>
  <meta charset='UTF-8'>
  <meta name='viewport' content='width=device-width, initial-scale=1'>
  <title>Placement Tracking Login</title>
  <link rel='stylesheet' href='/assets/style.css'>
</head>
<body>
  <div class='wrap'>
    <header class='hero'>
      <h1>Placement Tracking System</h1>
      <p>Mini project portal for placements. Login to continue.</p>
    </header>
    <section class='card'>
      <div class='panel-main'>
        <form class='admin-form' method='post' action='/login'>
          <h3>Login</h3>
          <div class='admin-grid'>
            <label>Username
              <input type='text' name='username' placeholder='Enter username' required>
            </label>
            <label>Password
              <input type='password' name='password' placeholder='Enter password' required>
            </label>
          </div>
          <button class='btn btn-primary' type='submit'>Login</button>
          <p class='msg'>Demo note: use <code>admin</code>/<code>admin</code> for Admin. Any other credentials go to Student mode.</p>
          {note}
        </form>
      </div>
    </section>
  </div>
</body>
</html>"""


def _crud(c: sqlite3.Connection, form: dict[str, list[str]]) -> tuple[str, str, str]:
    view = _get(form, "view", "open")
    table = _get(form, "table", "company")
    action = _get(form, "action")
    msg = ""

    if view == "student" and action == "student_apply" and table == "job":
        sid = _get(form, "stu_id")
        jid = _get(form, "job_id")
        if not sid.isdigit() or not jid.isdigit():
            return "job", view, "Invalid student/job for apply."
        try:
            c.execute(
                "INSERT INTO application (student_id, job_id, status, resume_link) VALUES (?, ?, 'Applied', ?)",
                (int(sid), int(jid), "https://storage.example.com/resumes/prefilled_student_resume.pdf"),
            )
            return "job", view, "Applied successfully."
        except sqlite3.IntegrityError:
            return "job", view, "You have already applied for this job."
        except Exception as e:
            return "job", view, f"Apply failed: {e}"

    if view != "admin":
        return table, view, "Only admin can modify records."
    if table not in EDITABLE_COLS:
        return "company", view, "Invalid table."

    pk = PK_COL[table]
    cols = EDITABLE_COLS[table]

    try:
        if action == "create":
            vals = [_get(form, f"f_{col}") for col in cols]
            q = f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(['?']*len(cols))})"
            c.execute(q, vals)
            msg = f"Added 1 record to {table}."
        elif action == "update":
            rid = _get(form, "row_id")
            if not rid.isdigit():
                return table, view, "Invalid row id."
            vals = [_get(form, f"f_{col}") for col in cols]
            set_sql = ", ".join([f"{col} = ?" for col in cols])
            c.execute(f"UPDATE {table} SET {set_sql} WHERE {pk} = ?", vals + [int(rid)])
            msg = f"Updated record #{rid} in {table}."
        elif action == "delete":
            rid = _get(form, "row_id")
            if not rid.isdigit():
                return table, view, "Invalid row id."
            c.execute(f"DELETE FROM {table} WHERE {pk} = ?", (int(rid),))
            msg = f"Deleted record #{rid} from {table}."
        else:
            msg = "Unknown action."
    except Exception as e:
        msg = f"Action failed: {e}"

    return table, view, msg


def _filter_form(
    table: str, view: str, raw: dict[str, list[str]], c: sqlite3.Connection, stu_ctx: dict[str, str]
) -> str:
    if view == "student" and table == "company":
        return ""

    qv = _get(raw, "q")
    industry = _get(raw, "industry")
    branch = _get(raw, "branch")
    min_cgpa = _get(raw, "min_cgpa")
    company_id = _get(raw, "company_id")
    min_pkg = _get(raw, "min_package")
    status = _get(raw, "status")

    industries = [r[0] for r in c.execute("SELECT DISTINCT industry_type FROM company ORDER BY 1")]
    branches = [r[0] for r in c.execute("SELECT DISTINCT branch FROM student ORDER BY 1")]
    companies = c.execute("SELECT company_id, name FROM company ORDER BY name").fetchall()

    def opt(vals, cur, all_label):
        out = [f'<option value="">{_esc(all_label)}</option>']
        for v in vals:
            out.append(f'<option value="{_esc(v)}"{" selected" if v == cur else ""}>{_esc(v)}</option>')
        return "".join(out)

    def opt_comp(rows, cur):
        out = ['<option value="">All companies</option>']
        for r in rows:
            cid = str(r["company_id"])
            out.append(f'<option value="{cid}"{" selected" if cid == cur else ""}>{_esc(r["name"])}</option>')
        return "".join(out)

    parts = [
        '<form class="filters" method="get" action="/">',
        f'<input type="hidden" name="table" value="{_esc(table)}">',
        f'<input type="hidden" name="view" value="{_esc(view)}">',
    ]
    if not (view == "student" and table == "application"):
        parts.append(f'<label>Search <input type="search" name="q" value="{_esc(qv)}" placeholder="Keywords..."></label>')
    if table == "company":
        parts.append(f'<label>Industry <select name="industry">{opt(industries, industry, "All industries")}</select></label>')
    elif table == "student" and view == "admin":
        parts.append(f'<label>Branch <select name="branch">{opt(branches, branch, "All branches")}</select></label>')
        parts.append(f'<label>Min CGPA <input type="number" name="min_cgpa" step="0.01" min="0" max="10" value="{_esc(min_cgpa)}"></label>')
    elif table == "job":
        parts.append(f'<label>Company <select name="company_id">{opt_comp(companies, company_id)}</select></label>')
        parts.append(f'<label>Min package <input type="number" name="min_package" step="1000" min="0" value="{_esc(min_pkg)}"></label>')
        if view == "admin":
            parts.append(f'<label>Min CGPA req. <input type="number" name="min_cgpa" step="0.01" min="0" max="10" value="{_esc(min_cgpa)}"></label>')
    elif table == "application":
        st_opts = ["<option value=''>All statuses</option>"]
        for s in STATUSES:
            st_opts.append(f"<option value=\"{_esc(s)}\"{' selected' if s == status else ''}>{_esc(s)}</option>")
        parts.append(f"<label>Status <select name='status'>{''.join(st_opts)}</select></label>")

    parts.append(
        '<div class="filter-actions">'
        '<button class="btn btn-primary" type="submit">Apply filters</button>'
        f'<a class="btn btn-ghost" href="/?{_qs(table, view, {k: stu_ctx[k] for k in STUDENT_CTX_KEYS})}">Reset</a>'
        '</div></form>'
    )
    return "".join(parts)


def _run_query(
    table: str, view: str, raw: dict[str, list[str]], c: sqlite3.Connection, stu_ctx: dict[str, str]
) -> tuple[list[sqlite3.Row], int, int, int, int]:
    qv = _get(raw, "q").strip()
    like = f"%{qv}%" if qv else None
    where = ["1=1"]
    args: list[object] = []

    if table == "company":
        if like:
            where.append("(name LIKE ? OR location LIKE ? OR IFNULL(website_url,'') LIKE ? OR industry_type LIKE ?)")
            args.extend([like, like, like, like])
        ind = _get(raw, "industry")
        if ind:
            where.append("industry_type = ?")
            args.append(ind)
    elif table == "student":
        if like:
            where.append("(name LIKE ? OR email LIKE ? OR phone LIKE ? OR branch LIKE ?)")
            args.extend([like, like, like, like])
        br = _get(raw, "branch")
        if br:
            where.append("branch = ?")
            args.append(br)
        mc = _get(raw, "min_cgpa")
        if mc:
            try:
                where.append("cgpa >= ?")
                args.append(float(mc))
            except ValueError:
                pass
    elif table == "job":
        if like:
            where.append("(role LIKE ? OR deadline_date LIKE ? OR posted_at LIKE ?)")
            args.extend([like, like, like])
        cid = _get(raw, "company_id")
        if cid.isdigit():
            where.append("company_id = ?")
            args.append(int(cid))
        mp = _get(raw, "min_package")
        if mp:
            try:
                where.append("package_amount >= ?")
                args.append(float(mp))
            except ValueError:
                pass
        mc = _get(raw, "min_cgpa")
        if mc:
            try:
                where.append("min_cgpa >= ?")
                args.append(float(mc))
            except ValueError:
                pass
        if view == "student" and stu_ctx.get("stu_cgpa"):
            try:
                where.append("min_cgpa <= ?")
                args.append(float(stu_ctx["stu_cgpa"]))
            except ValueError:
                pass
    elif table == "application":
        if like:
            where.append("(status LIKE ? OR applied_at LIKE ? OR IFNULL(resume_link,'') LIKE ?)")
            args.extend([like, like, like])
        st = _get(raw, "status")
        if st:
            where.append("status = ?")
            args.append(st)
        if view == "student":
            sid = stu_ctx.get("stu_id", "")
            if sid.isdigit():
                where.append("student_id = ?")
                args.append(int(sid))
            else:
                where.append("1=0")

    wsql = " AND ".join(where)
    count_sql = f"SELECT COUNT(*) FROM {table} WHERE {wsql}"
    rows_sql = f"SELECT * FROM {table} WHERE {wsql} ORDER BY 1 ASC LIMIT ? OFFSET ?"
    if table == "job":
        count_sql = (
            "SELECT COUNT(*) FROM job j JOIN company c ON c.company_id = j.company_id "
            f"WHERE {wsql.replace('company_id', 'j.company_id').replace('role', 'j.role').replace('package_amount', 'j.package_amount').replace('min_cgpa', 'j.min_cgpa').replace('deadline_date', 'j.deadline_date').replace('posted_at', 'j.posted_at')}"
        )
        rows_sql = (
            "SELECT j.*, c.name AS company_name "
            "FROM job j JOIN company c ON c.company_id = j.company_id "
            f"WHERE {wsql.replace('company_id', 'j.company_id').replace('role', 'j.role').replace('package_amount', 'j.package_amount').replace('min_cgpa', 'j.min_cgpa').replace('deadline_date', 'j.deadline_date').replace('posted_at', 'j.posted_at')} "
            "ORDER BY j.job_id ASC LIMIT ? OFFSET ?"
        )
    elif table == "application" and view == "student":
        count_sql = (
            "SELECT COUNT(*) FROM application a "
            f"WHERE {wsql.replace('student_id', 'a.student_id').replace('status', 'a.status').replace('applied_at', 'a.applied_at').replace('resume_link', 'a.resume_link')}"
        )
        rows_sql = (
            "SELECT a.*, j.role AS job_role, c.name AS company_name "
            "FROM application a "
            "JOIN job j ON j.job_id = a.job_id "
            "JOIN company c ON c.company_id = j.company_id "
            f"WHERE {wsql.replace('student_id', 'a.student_id').replace('status', 'a.status').replace('applied_at', 'a.applied_at').replace('resume_link', 'a.resume_link')} "
            "ORDER BY a.application_id ASC LIMIT ? OFFSET ?"
        )

    count = int(c.execute(count_sql, args).fetchone()[0])

    page_size = 10
    raw_page = _get(raw, "page", "1")
    try:
        page = max(1, int(raw_page))
    except ValueError:
        page = 1

    total_pages = max(1, (count + page_size - 1) // page_size)
    if page > total_pages:
        page = total_pages
    offset = (page - 1) * page_size

    paged_args = list(args) + [page_size, offset]
    rows = list(c.execute(rows_sql, paged_args))
    return rows, count, page, page_size, total_pages


def _crud_forms(table: str, view: str, rows: list[sqlite3.Row], raw: dict[str, list[str]]) -> str:
    if view != "admin":
        return ""

    pk = PK_COL[table]
    cols = EDITABLE_COLS[table]
    edit_id = _get(raw, "edit_id")
    edit_row = None
    if edit_id.isdigit():
        for r in rows:
            if str(r[pk]) == edit_id:
                edit_row = r
                break

    def input_for(col: str, val: str = "") -> str:
        t = "text"
        step = ""
        if col in {"cgpa", "package_amount", "min_cgpa"}:
            t = "number"
            step = " step='0.01'"
        elif col in {"company_id", "student_id", "job_id"}:
            t = "number"
        elif col in {"deadline_date"}:
            t = "date"
        elif col in {"posted_at", "applied_at"}:
            t = "text"
        return (
            f"<label>{_esc(col)}"
            f"<input type='{t}'{step} name='f_{_esc(col)}' value='{_esc(val)}'></label>"
        )

    add_fields = "".join([input_for(c) for c in cols])
    add_form = (
        '<form class="admin-form" method="post" action="/">'
        f'<input type="hidden" name="view" value="{_esc(view)}">'
        f'<input type="hidden" name="table" value="{_esc(table)}">'
        '<input type="hidden" name="action" value="create">'
        f"<h3>Add {TABLE_LABEL[table][:-1] if TABLE_LABEL[table].endswith('s') else TABLE_LABEL[table]}</h3>"
        f"<div class='admin-grid'>{add_fields}</div>"
        "<button class='btn btn-primary' type='submit'>Add Record</button>"
        "</form>"
    )

    edit_form = ""
    if edit_row is not None:
        edit_fields = "".join([input_for(c, str(edit_row[c])) for c in cols])
        edit_form = (
            '<form class="admin-form" method="post" action="/">'
            f'<input type="hidden" name="view" value="{_esc(view)}">'
            f'<input type="hidden" name="table" value="{_esc(table)}">'
            '<input type="hidden" name="action" value="update">'
            f"<input type='hidden' name='row_id' value='{_esc(edit_id)}'>"
            f"<h3>Edit Record #{_esc(edit_id)}</h3>"
            f"<div class='admin-grid'>{edit_fields}</div>"
            "<div class='admin-actions'>"
            "<button class='btn btn-primary' type='submit'>Save Changes</button>"
            f"<a class='btn btn-ghost' href='/?{_qs(table, view)}'>Cancel</a>"
            "</div></form>"
        )

    return add_form + edit_form


def page_index(table: str, view: str, raw: dict[str, list[str]], flash: str = "") -> str:
    label = TABLE_LABEL.get(table, table)
    rows: list[sqlite3.Row] = []
    count = 0
    page = 1
    page_size = 10
    total_pages = 1
    err = ""
    applied_job_ids: set[int] = set()

    try:
        with _conn() as c:
            stu_ctx = _student_context(raw, c)
            rows, count, page, page_size, total_pages = _run_query(table, view, raw, c, stu_ctx)
            filter_html = _filter_form(table, view, raw, c, stu_ctx)
            if view == "student" and table == "job" and stu_ctx.get("stu_id", "").isdigit():
                sid = int(stu_ctx["stu_id"])
                applied_job_ids = {
                    int(r[0]) for r in c.execute("SELECT job_id FROM application WHERE student_id = ?", (sid,)).fetchall()
                }
    except Exception as e:
        stu_ctx = {k: "" for k in STUDENT_CTX_KEYS}
        filter_html = ""
        err = f"Database error: {e}"

    nav = []
    for key, lab in TABLES:
        if key not in VIEW_ACCESS[view]:
            continue
        nav_extra = {k: stu_ctx[k] for k in STUDENT_CTX_KEYS} if view == "student" else None
        nav.append(
            f'<a href="/?{_qs(key, view, nav_extra)}" class="{'active' if key == table else ''}">{_esc(lab)}</a>'
        )

    admin_forms = _crud_forms(table, view, rows, raw)
    if view == "student" and table == "application":
        cur_status = _get(raw, "status")
        st_opts = ["<option value=''>All statuses</option>"]
        for s in STATUSES:
            st_opts.append(f"<option value=\"{_esc(s)}\"{' selected' if s == cur_status else ''}>{_esc(s)}</option>")
        filter_html = (
            '<form class="filters" method="get" action="/">'
            '<input type="hidden" name="table" value="application">'
            '<input type="hidden" name="view" value="student">'
            f'<input type="hidden" name="stu_id" value="{_esc(stu_ctx.get("stu_id", ""))}">'
            f'<input type="hidden" name="stu_email" value="{_esc(stu_ctx.get("stu_email", ""))}">'
            f'<input type="hidden" name="stu_name" value="{_esc(stu_ctx.get("stu_name", ""))}">'
            f'<input type="hidden" name="stu_branch" value="{_esc(stu_ctx.get("stu_branch", ""))}">'
            f'<input type="hidden" name="stu_cgpa" value="{_esc(stu_ctx.get("stu_cgpa", ""))}">'
            f"<label>Status <select name='status'>{''.join(st_opts)}</select></label>"
            '<div class="filter-actions"><button class="btn btn-primary" type="submit">Apply</button>'
            f'<a class="btn btn-ghost" href="/?{_qs("application", "student", {k: stu_ctx.get(k, "") for k in STUDENT_CTX_KEYS})}">Reset</a>'
            "</div></form>"
        )

    body: list[str] = [filter_html]
    if admin_forms:
        body.append(admin_forms)
    if flash:
        body.append(f'<p class="msg">{_esc(flash)}</p>')
    if err:
        body.append(f'<p class="msg error">{_esc(err)}</p>')
    elif not rows:
        body.append('<p class="msg">No rows match your filters.</p>')
    else:
        cols = list(rows[0].keys())
        th = "".join([f"<th>{_esc(c)}</th>" for c in cols])
        if view == "admin":
            th += "<th>Actions</th>"
        elif view == "student" and table == "job":
            th += "<th>Apply</th>"

        tr_rows = []
        pk = PK_COL[table]
        for r in rows:
            tds = []
            for col in cols:
                val = str(r[col])
                if table == "application" and col == "status":
                    tds.append(f'<td><span class="badge {_badge_class(val)}">{_esc(val)}</span></td>')
                elif _is_num_col(col):
                    tds.append(f'<td class="num">{_esc(val)}</td>')
                else:
                    tds.append(f"<td>{_esc(val)}</td>")

            if view == "admin":
                rid = str(r[pk])
                edit_href = "/?" + _qs(table, view, {"edit_id": rid})
                actions = (
                    '<td class="row-actions">'
                    f'<a class="btn btn-ghost btn-sm" href="{_esc(edit_href)}">Edit</a>'
                    '<form method="post" action="/" onsubmit="return confirm(\'Delete this record?\')">'
                    f'<input type="hidden" name="view" value="{_esc(view)}">'
                    f'<input type="hidden" name="table" value="{_esc(table)}">'
                    '<input type="hidden" name="action" value="delete">'
                    f'<input type="hidden" name="row_id" value="{_esc(rid)}">'
                    '<button class="btn btn-danger btn-sm" type="submit">Delete</button>'
                    '</form></td>'
                )
                tds.append(actions)
            elif view == "student" and table == "job":
                job_id = int(r["job_id"])
                if job_id in applied_job_ids:
                    tds.append('<td><span class="badge badge-applied">Applied</span></td>')
                else:
                    sid_val = _esc(stu_ctx.get("stu_id", ""))
                    apply_cell = (
                        '<td class="row-actions">'
                        '<form method="post" action="/" '
                        'onsubmit="return confirm(\'Apply with prefilled data?\\nStatus: Applied\\nResume: prefilled_student_resume.pdf\')">'
                        '<input type="hidden" name="action" value="student_apply">'
                        '<input type="hidden" name="table" value="job">'
                        '<input type="hidden" name="view" value="student">'
                        f'<input type="hidden" name="stu_id" value="{sid_val}">'
                        f'<input type="hidden" name="job_id" value="{job_id}">'
                        '<button class="btn btn-primary btn-sm" type="submit">Apply</button>'
                        '</form></td>'
                    )
                    tds.append(apply_cell)

            tr_rows.append("<tr>" + "".join(tds) + "</tr>")

        body.append(
            '<div class="table-scroll"><table class="data"><thead><tr>'
            + th
            + "</tr></thead><tbody>"
            + "".join(tr_rows)
            + "</tbody></table></div>"
        )

    if not err and count > page_size:
        keep_keys = ["q", "industry", "branch", "min_cgpa", "company_id", "min_package", "status", *STUDENT_CTX_KEYS]
        keep = {k: _get(raw, k) for k in keep_keys if _get(raw, k) != ""}
        prev_link = ""
        next_link = ""
        if page > 1:
            prev_link = f'<a class="btn btn-ghost btn-sm" href="/?{_qs(table, view, {**keep, "page": str(page - 1)})}">Previous</a>'
        if page < total_pages:
            next_link = f'<a class="btn btn-ghost btn-sm" href="/?{_qs(table, view, {**keep, "page": str(page + 1)})}">Next</a>'
        body.append(
            f'<div class="filter-actions"><span class="count">Page {page} of {total_pages}</span>{prev_link}{next_link}</div>'
        )

    mode_sub = {"student": "Student mode", "admin": "Admin mode"}[view]
    student_badge = ""
    if view == "student":
        if stu_ctx.get("stu_id"):
            student_badge = f"<span class='pill'>Logged in as: {_esc(stu_ctx.get('stu_name') or stu_ctx['stu_email'] or ('ID ' + stu_ctx['stu_id']))}</span>"
        else:
            student_badge = "<span class='pill'>Student profile not loaded</span>"
    profile_card = ""
    if view == "student" and stu_ctx.get("stu_id"):
        profile_card = (
            "<section class='card' style='margin-bottom:1rem;'>"
            "<div class='card-head'><h2>Your Profile</h2></div>"
            "<div class='panel-main'>"
            f"<p><strong>Name:</strong> {_esc(stu_ctx.get('stu_name', ''))}</p>"
            f"<p><strong>Email:</strong> {_esc(stu_ctx.get('stu_email', ''))}</p>"
            f"<p><strong>Branch:</strong> {_esc(stu_ctx.get('stu_branch', ''))}</p>"
            f"<p><strong>CGPA:</strong> {_esc(stu_ctx.get('stu_cgpa', ''))}</p>"
            "</div></section>"
        )
    logout_link = "<a class='btn btn-ghost btn-sm' href='/logout'>Logout</a>"

    return f"""<!doctype html>
<html lang='en'>
<head>
  <meta charset='UTF-8'>
  <meta name='viewport' content='width=device-width, initial-scale=1'>
  <title>Placement Tracking — {label}</title>
  <link rel='stylesheet' href='/assets/style.css'>
</head>
<body>
  <div class='wrap'>
    <header class='hero'>
      <h1>Placement Tracking System</h1>
      <p>Track jobs, applications, and student records in one place.</p>
      <div class='hero-meta'>
        <span class='pill'>{_esc(mode_sub)}</span>
        {student_badge}
        {logout_link}
      </div>
    </header>
    {profile_card}

    <div class='tab-rail'>
      <nav class='tables' aria-label='Tables'>
        {''.join(nav)}
      </nav>
    </div>

    <section class='card'>
      <div class='card-head'>
        <h2>{_esc(label)}</h2>
        <span class='count'>{count} rows shown</span>
      </div>
      <div class='panel-main'>
        {''.join(body)}
      </div>
    </section>

    <footer class='site'>
      Mode: <code>{_esc(view)}</code> · DB: <code>database/placement.sqlite</code>
    </footer>
  </div>
  <script src='/assets/app.js' defer></script>
</body>
</html>"""


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/") or "/"
    method = environ.get("REQUEST_METHOD", "GET")

    if path == "/assets/style.css":
        if not CSS_PATH.is_file():
            start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
            return [b"Not Found"]
        data = CSS_PATH.read_bytes()
        start_response("200 OK", [("Content-Type", "text/css; charset=utf-8"), ("Content-Length", str(len(data)))])
        return [data]

    if path == "/assets/app.js":
        if not JS_PATH.is_file():
            start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
            return [b"Not Found"]
        data = JS_PATH.read_bytes()
        start_response("200 OK", [("Content-Type", "application/javascript; charset=utf-8"), ("Content-Length", str(len(data)))])
        return [data]

    if path not in {"/", "/login", "/logout"}:
        start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
        return [b"Not Found"]

    sid = _cookie_sid(environ)
    session = SESSIONS.get(sid)

    if path == "/logout":
        if sid in SESSIONS:
            del SESSIONS[sid]
        headers = [("Content-Type", "text/html; charset=utf-8")]
        _clear_cookie(headers)
        html = _login_page("Logged out successfully.").encode("utf-8")
        start_response("200 OK", headers + [("Content-Length", str(len(html)))])
        return [html]

    if path == "/login":
        if method == "GET":
            html = _login_page().encode("utf-8")
            start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(html)))])
            return [html]
        if method != "POST":
            start_response("405 Method Not Allowed", [("Content-Type", "text/plain; charset=utf-8")])
            return [b"Method Not Allowed"]

        form = _parse_post(environ)
        username = _get(form, "username").strip().lower()
        password = _get(form, "password").strip()
        role = "admin" if username == "admin" and password == "admin" else "student"

        ctx = {"role": role, "username": username or "student"}
        if role == "student":
            email = FAKE_STUDENTS.get(username, "")
            if not email and username:
                email = f"{username}@campus.edu"
            with _conn() as c:
                row = None
                if email:
                    row = c.execute(
                        "SELECT student_id, name, email, branch, cgpa FROM student WHERE email = ?",
                        (email,),
                    ).fetchone()
                if row is None:
                    row = c.execute(
                        "SELECT student_id, name, email, branch, cgpa FROM student ORDER BY student_id LIMIT 1"
                    ).fetchone()
                ctx.update(
                    {
                        "stu_id": str(row["student_id"]),
                        "stu_email": str(row["email"]),
                        "stu_name": str(row["name"]),
                        "stu_branch": str(row["branch"]),
                        "stu_cgpa": str(row["cgpa"]),
                    }
                )

        sid = secrets.token_urlsafe(24)
        SESSIONS[sid] = ctx
        target_table = "company" if role == "student" else "company"
        qs = _qs(target_table, role, {k: ctx.get(k, "") for k in STUDENT_CTX_KEYS})
        headers = [("Status", "302 Found"), ("Location", f"/?{qs}")]
        _set_cookie(headers, sid)
        start_response("302 Found", headers)
        return [b""]

    # path == "/"
    if not session:
        html = _login_page("Please login first.").encode("utf-8")
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(html)))])
        return [html]

    flash = ""
    view = session.get("role", "student")
    if method == "POST":
        form = _parse_post(environ)
        form["view"] = [view]
        with _conn() as c:
            table, _v, flash = _crud(c, form)
            c.commit()
        raw = {"table": [table], "view": [view], **{k: [session.get(k, "")] for k in STUDENT_CTX_KEYS}}
    elif method == "GET":
        raw = parse_qs(environ.get("QUERY_STRING", ""))
        table = _get(raw, "table", VIEW_ACCESS[view][0])
        raw["view"] = [view]
        for k in STUDENT_CTX_KEYS:
            if session.get(k):
                raw[k] = [session[k]]
    else:
        start_response("405 Method Not Allowed", [("Content-Type", "text/plain; charset=utf-8")])
        return [b"Method Not Allowed"]

    allowed = VIEW_ACCESS[view]
    table = _get(raw, "table", allowed[0])
    if table not in allowed:
        table = allowed[0]

    html = page_index(table, view, raw, flash=flash).encode("utf-8")
    start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(html)))])
    return [html]


def main() -> None:
    init_db()
    host = "127.0.0.1"
    port = 8080
    print(f"Placement viewer: http://{host}:{port}/")
    print("Press Ctrl+C to stop.")
    with make_server(host, port, app) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    main()

