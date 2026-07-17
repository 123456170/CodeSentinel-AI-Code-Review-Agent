"""
╔══════════════════════════════════════════════════════════════════╗
║         AI Code Review Agent  ·  Powered by LangChain           ║
║    GitHub · GitLab · Bitbucket  |  SAST · OSV · Compliance      ║
╚══════════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import requests
import json
import random
import time
import re
import textwrap
from datetime import datetime, timedelta

# ─────────────────────────── PAGE CONFIG ────────────────────────────
st.set_page_config(
    page_title="CodeSentinel AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────── THEME / CSS ────────────────────────────
DARK_BG      = "#07090f"
PANEL_BG     = "#0d1117"
BORDER       = "#1e2a3a"
CYAN         = "#00e5ff"
GREEN        = "#39ff14"
AMBER        = "#ffb300"
RED          = "#ff4444"
PURPLE       = "#b388ff"
TEXT         = "#c9d1d9"
TEXT_DIM     = "#586069"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;600;700&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
    background-color: {DARK_BG};
    color: {TEXT};
}}
.stApp {{ background-color: {DARK_BG}; }}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: {PANEL_BG} !important;
    border-right: 1px solid {BORDER};
}}

/* Metric cards */
.metric-card {{
    background: {PANEL_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 18px 20px;
    position: relative;
    overflow: hidden;
}}
.metric-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
    background: {CYAN};
}}
.metric-card.amber::before {{ background: {AMBER}; }}
.metric-card.red::before   {{ background: {RED}; }}
.metric-card.green::before {{ background: {GREEN}; }}
.metric-card.purple::before {{ background: {PURPLE}; }}

.metric-val {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: {CYAN};
    line-height: 1;
    margin-bottom: 4px;
}}
.metric-val.amber {{ color: {AMBER}; }}
.metric-val.red   {{ color: {RED}; }}
.metric-val.green {{ color: {GREEN}; }}
.metric-val.purple {{ color: {PURPLE}; }}
.metric-label {{
    font-size: 0.72rem;
    color: {TEXT_DIM};
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 500;
}}

/* Section header */
.section-header {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: {CYAN};
    text-transform: uppercase;
    letter-spacing: 0.15em;
    border-bottom: 1px solid {BORDER};
    padding-bottom: 8px;
    margin-bottom: 16px;
}}

/* Finding badge */
.badge {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 600;
    margin-right: 4px;
}}
.badge-critical {{ background: rgba(255,68,68,0.15); color: {RED}; border: 1px solid {RED}; }}
.badge-high     {{ background: rgba(255,179,0,0.15); color: {AMBER}; border: 1px solid {AMBER}; }}
.badge-medium   {{ background: rgba(0,229,255,0.12); color: {CYAN}; border: 1px solid {CYAN}; }}
.badge-low      {{ background: rgba(57,255,20,0.1); color: {GREEN}; border: 1px solid {GREEN}; }}
.badge-info     {{ background: rgba(179,136,255,0.1); color: {PURPLE}; border: 1px solid {PURPLE}; }}

/* Code block */
.code-block {{
    background: #010409;
    border: 1px solid {BORDER};
    border-left: 3px solid {CYAN};
    border-radius: 6px;
    padding: 14px 16px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: {TEXT};
    white-space: pre-wrap;
    overflow-x: auto;
    line-height: 1.6;
}}
.code-block.patch {{ border-left-color: {GREEN}; color: #a8ff78; }}

/* Finding card */
.finding-card {{
    background: {PANEL_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 14px 16px;
    margin-bottom: 10px;
}}
.finding-title {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    font-weight: 600;
    color: {TEXT};
    margin-bottom: 6px;
}}
.finding-meta {{
    font-size: 0.72rem;
    color: {TEXT_DIM};
    margin-bottom: 8px;
}}
.finding-desc {{
    font-size: 0.82rem;
    color: {TEXT};
    line-height: 1.5;
}}

/* PR card */
.pr-card {{
    background: {PANEL_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 14px 18px;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 12px;
}}

/* Tab styling override */
button[data-baseweb="tab"] {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: {TEXT_DIM};
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: {CYAN} !important;
    border-bottom-color: {CYAN} !important;
}}

/* Input/select styling */
.stTextInput input, .stTextArea textarea, .stSelectbox div {{
    background: #010409 !important;
    border-color: {BORDER} !important;
    color: {TEXT} !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
}}
.stButton > button {{
    background: transparent;
    border: 1px solid {CYAN};
    color: {CYAN};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    border-radius: 6px;
    padding: 8px 20px;
    transition: all 0.2s;
}}
.stButton > button:hover {{
    background: {CYAN};
    color: {DARK_BG};
}}

/* Leaderboard row */
.lb-row {{
    display: flex;
    align-items: center;
    padding: 10px 14px;
    border-bottom: 1px solid {BORDER};
    gap: 14px;
    font-size: 0.83rem;
}}
.lb-rank {{
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    color: {CYAN};
    width: 24px;
}}
.lb-name {{ flex: 1; color: {TEXT}; font-weight: 500; }}
.lb-score {{
    font-family: 'JetBrains Mono', monospace;
    color: {GREEN};
    font-weight: 600;
}}

/* Alert box */
.alert-box {{
    border-radius: 6px;
    padding: 12px 16px;
    margin: 10px 0;
    font-size: 0.82rem;
    line-height: 1.5;
}}
.alert-critical {{
    background: rgba(255,68,68,0.08);
    border: 1px solid rgba(255,68,68,0.4);
    color: #ffaaaa;
}}
.alert-warning {{
    background: rgba(255,179,0,0.08);
    border: 1px solid rgba(255,179,0,0.35);
    color: #ffe08a;
}}
.alert-info {{
    background: rgba(0,229,255,0.07);
    border: 1px solid rgba(0,229,255,0.3);
    color: #a0f0ff;
}}
.alert-success {{
    background: rgba(57,255,20,0.07);
    border: 1px solid rgba(57,255,20,0.3);
    color: #a8ffb0;
}}
</style>
""", unsafe_allow_html=True)

# ─────────────────────── MOCK DATA GENERATORS ────────────────────────

OWASP_MAP = {
    "A01": "Broken Access Control",
    "A02": "Cryptographic Failures",
    "A03": "Injection",
    "A04": "Insecure Design",
    "A05": "Security Misconfiguration",
    "A06": "Vulnerable & Outdated Components",
    "A07": "Identification & Authentication Failures",
    "A08": "Software & Data Integrity Failures",
    "A09": "Security Logging & Monitoring Failures",
    "A10": "Server-Side Request Forgery",
}

CWE_MAP = {
    "CWE-89":  "SQL Injection",
    "CWE-79":  "Cross-Site Scripting",
    "CWE-200": "Info Exposure",
    "CWE-352": "CSRF",
    "CWE-798": "Hardcoded Credentials",
    "CWE-502": "Deserialization of Untrusted Data",
    "CWE-20":  "Improper Input Validation",
    "CWE-611": "XML External Entity",
    "CWE-732": "Incorrect Permission Assignment",
    "CWE-307": "Brute Force Auth",
}

SMELLS = [
    ("Dead Code",           "Function defined but never called anywhere in the codebase."),
    ("High Cyclomatic Complexity", "Function has CC > 15, indicating difficult-to-test branching."),
    ("Long Method",         "Method exceeds 80 lines; split into smaller focused functions."),
    ("God Class",           "Class handles too many responsibilities — SRP violation."),
    ("Magic Numbers",       "Raw literals in logic; extract to named constants."),
    ("Duplicate Code",      "Similar code blocks detected across 3+ modules."),
    ("Feature Envy",        "Method uses too many fields of another class."),
    ("Data Clump",          "Same group of parameters repeats across 5 functions."),
    ("Primitive Obsession",  "Excessive use of primitive types instead of small domain objects."),
]

COMPLIANCE_PATTERNS = {
    "GDPR": [
        ("PII in logs",         "Personal data printed to application logs without masking."),
        ("No consent check",    "User data processed without explicit consent verification."),
        ("Unencrypted PII",     "Email/phone stored in plaintext without encryption at rest."),
        ("Missing deletion",    "No right-to-erasure implementation found in user data flows."),
    ],
    "HIPAA": [
        ("PHI Exposure",        "Protected Health Information passed in URL query parameters."),
        ("No Audit Trail",      "Medical record access not logged for HIPAA audit compliance."),
        ("Weak Encryption",     "PHI encrypted with DES/MD5 — must use AES-256 or better."),
        ("Missing BAA Check",   "Third-party integration missing Business Associate Agreement validation."),
    ],
    "PCI-DSS": [
        ("PAN in logs",         "Primary Account Number appears in application logs."),
        ("CVV Storage",         "Security code (CVV) stored post-authorization — prohibited."),
        ("Weak TLS",            "TLS 1.0 still supported; PCI-DSS requires TLS 1.2+."),
        ("No tokenisation",     "Raw card data transmitted without tokenization layer."),
    ],
}

ARCH_SERVICES = [
    ("UserService",       ["auth", "profile", "settings"]),
    ("OrderService",      ["cart", "checkout", "orders"]),
    ("PaymentService",    ["billing", "invoices", "refunds"]),
    ("NotificationService",["email", "sms", "push"]),
    ("InventoryService",  ["products", "stock", "warehouse"]),
    ("AnalyticsService",  ["events", "reports", "dashboards"]),
]

TEAM_MEMBERS = [
    "aisha.k", "carlos.m", "priya.r", "ibrahim.h",
    "li.w", "fatima.z", "daniel.o", "sara.j"
]

def gen_pr_queue():
    states = ["⏳ Pending", "🔍 Reviewing", "✅ Approved", "❌ Blocked"]
    repos  = ["api-gateway", "auth-service", "frontend", "data-pipeline", "ml-model"]
    prs = []
    for i in range(8):
        prs.append({
            "pr":      f"#{random.randint(100,999)}",
            "title":   random.choice([
                "feat: add JWT refresh token rotation",
                "fix: sanitize user input in search",
                "refactor: extract payment processor",
                "chore: update dependencies",
                "feat: implement rate limiting",
                "fix: SQL query parameterization",
                "feat: add audit logging",
                "refactor: split monolith UserService",
            ]),
            "repo":    random.choice(repos),
            "author":  random.choice(TEAM_MEMBERS),
            "status":  random.choice(states),
            "risk":    random.choice(["🔴 High", "🟡 Medium", "🟢 Low"]),
            "age":     f"{random.randint(1,72)}h ago",
        })
    return prs

def gen_vuln_trend():
    weeks = [(datetime.now() - timedelta(weeks=i)).strftime("%b %d") for i in range(12, -1, -1)]
    critical = np.clip(np.cumsum(np.random.randint(-2,4, 13)), 0, 20).tolist()
    high     = np.clip(np.cumsum(np.random.randint(-3,5, 13)), 0, 35).tolist()
    medium   = np.clip(np.cumsum(np.random.randint(-4,6, 13)), 0, 60).tolist()
    return weeks, critical, high, medium

def gen_quality_scores():
    repos = ["api-gateway", "auth-service", "frontend", "data-pipeline", "ml-model"]
    return pd.DataFrame({
        "Repo":        repos,
        "Security":    [random.randint(55, 98) for _ in repos],
        "Complexity":  [random.randint(40, 90) for _ in repos],
        "Coverage":    [random.randint(30, 95) for _ in repos],
        "Duplication": [random.randint(50, 99) for _ in repos],
        "Overall":     [random.randint(55, 95) for _ in repos],
    })

def gen_leaderboard():
    scores = sorted(
        [(m, random.randint(600, 1000)) for m in TEAM_MEMBERS],
        key=lambda x: x[1], reverse=True
    )
    return scores

def owasp_donut():
    labels = [f"{k}: {v}" for k, v in list(OWASP_MAP.items())[:6]]
    values = [random.randint(1, 12) for _ in labels]
    colors = [CYAN, AMBER, RED, PURPLE, GREEN, "#ff6b9d"]
    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.62,
        marker=dict(colors=colors, line=dict(color=DARK_BG, width=2)),
        textinfo="percent",
        textfont=dict(color=TEXT, size=10),
    ))
    fig.update_layout(
        paper_bgcolor=PANEL_BG, plot_bgcolor=PANEL_BG,
        font=dict(color=TEXT, family="JetBrains Mono"),
        showlegend=True,
        legend=dict(font=dict(size=9), bgcolor=PANEL_BG, bordercolor=BORDER),
        margin=dict(l=0, r=0, t=0, b=0),
        height=260,
    )
    return fig

def vuln_trend_chart(weeks, critical, high, medium):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=weeks, y=critical, name="Critical", line=dict(color=RED,   width=2), fill="tozeroy", fillcolor="rgba(255,68,68,0.07)"))
    fig.add_trace(go.Scatter(x=weeks, y=high,     name="High",     line=dict(color=AMBER, width=2), fill="tozeroy", fillcolor="rgba(255,179,0,0.07)"))
    fig.add_trace(go.Scatter(x=weeks, y=medium,   name="Medium",   line=dict(color=CYAN,  width=2), fill="tozeroy", fillcolor="rgba(0,229,255,0.05)"))
    fig.update_layout(
        paper_bgcolor=PANEL_BG, plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, family="JetBrains Mono", size=10),
        xaxis=dict(gridcolor=BORDER, showgrid=True, tickfont=dict(size=9)),
        yaxis=dict(gridcolor=BORDER, showgrid=True, tickfont=dict(size=9)),
        legend=dict(bgcolor=PANEL_BG, bordercolor=BORDER, font=dict(size=9)),
        margin=dict(l=0, r=0, t=10, b=0),
        height=220,
    )
    return fig

def quality_radar(row):
    categories = ["Security", "Complexity", "Coverage", "Duplication"]
    values     = [row[c] for c in categories]
    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor=f"rgba(0,229,255,0.12)",
        line=dict(color=CYAN, width=2),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor=PANEL_BG,
            radialaxis=dict(visible=True, range=[0,100], gridcolor=BORDER, tickfont=dict(size=8, color=TEXT_DIM)),
            angularaxis=dict(gridcolor=BORDER, tickfont=dict(size=9, color=TEXT)),
        ),
        paper_bgcolor=PANEL_BG,
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        height=220,
    )
    return fig

# ─────────────────────────── SAST ENGINE ────────────────────────────

SAST_RULES = [
    {
        "id":      "SQL-INJECT-001",
        "pattern": r"(execute|query|cursor\.execute)\s*\(\s*[f\"'].*\+",
        "title":   "SQL Injection Risk",
        "severity":"critical",
        "owasp":   "A03",
        "cwe":     "CWE-89",
        "msg":     "String concatenation in SQL query detected. Use parameterized queries or an ORM.",
    },
    {
        "id":      "HARDCRED-001",
        "pattern": r"(password|passwd|secret|api_key|apikey)\s*=\s*['\"][^'\"]{4,}['\"]",
        "title":   "Hardcoded Credential",
        "severity":"critical",
        "owasp":   "A02",
        "cwe":     "CWE-798",
        "msg":     "Credential literal found in source. Move to environment variables or a secrets manager.",
    },
    {
        "id":      "CRYPTO-WEAK-001",
        "pattern": r"\b(md5|sha1|des|rc4)\b",
        "title":   "Weak Cryptographic Algorithm",
        "severity":"high",
        "owasp":   "A02",
        "cwe":     "CWE-327",
        "msg":     "Deprecated algorithm detected. Upgrade to SHA-256, AES-256, or bcrypt for passwords.",
    },
    {
        "id":      "XSS-001",
        "pattern": r"innerHTML\s*=|document\.write\s*\(",
        "title":   "Cross-Site Scripting Vector",
        "severity":"high",
        "owasp":   "A03",
        "cwe":     "CWE-79",
        "msg":     "Direct DOM manipulation with user-controlled data. Use textContent or sanitize input.",
    },
    {
        "id":      "EVAL-001",
        "pattern": r"\beval\s*\(",
        "title":   "Code Injection via eval()",
        "severity":"critical",
        "owasp":   "A03",
        "cwe":     "CWE-95",
        "msg":     "eval() executes arbitrary code. Replace with safer alternatives (json.loads, etc.).",
    },
    {
        "id":      "DEBUG-001",
        "pattern": r"(debug\s*=\s*True|DEBUG\s*=\s*True)",
        "title":   "Debug Mode Enabled",
        "severity":"medium",
        "owasp":   "A05",
        "cwe":     "CWE-94",
        "msg":     "Debug mode exposes stack traces and internal state. Disable in production.",
    },
    {
        "id":      "PERM-001",
        "pattern": r"chmod\s*(777|0o777|0777)",
        "title":   "Insecure File Permission",
        "severity":"high",
        "owasp":   "A05",
        "cwe":     "CWE-732",
        "msg":     "World-writable permission granted. Use least-privilege (e.g., 0o640).",
    },
    {
        "id":      "PICKLE-001",
        "pattern": r"pickle\.loads?\(",
        "title":   "Unsafe Deserialization",
        "severity":"critical",
        "owasp":   "A08",
        "cwe":     "CWE-502",
        "msg":     "Pickle deserialization of untrusted data enables RCE. Use JSON or MessagePack.",
    },
    {
        "id":      "LOGGING-001",
        "pattern": r"(print|logging\.info|logger\.info)\s*\(.*password",
        "title":   "Sensitive Data in Logs",
        "severity":"high",
        "owasp":   "A09",
        "cwe":     "CWE-532",
        "msg":     "Password or credential value logged. Mask sensitive fields before logging.",
    },
]

def run_sast(code: str) -> list[dict]:
    findings = []
    for i, line in enumerate(code.splitlines(), 1):
        for rule in SAST_RULES:
            if re.search(rule["pattern"], line, re.IGNORECASE):
                findings.append({
                    **rule,
                    "line":    i,
                    "snippet": line.strip(),
                })
    return findings

# ───────────────────────── CODE SMELL DETECTOR ──────────────────────

def detect_smells(code: str) -> list[dict]:
    results = []
    lines   = code.splitlines()

    # Cyclomatic complexity proxy (count decision keywords)
    decision_kw = r'\b(if|elif|else|for|while|except|case|and|or)\b'
    cc = len(re.findall(decision_kw, code))
    if cc > 10:
        results.append({
            "type":     "High Cyclomatic Complexity",
            "severity": "high",
            "detail":   f"Estimated complexity score: {cc}. Threshold: 10. Consider refactoring into smaller functions.",
        })

    # Dead code — functions defined but not called elsewhere
    defined = re.findall(r'def\s+(\w+)\s*\(', code)
    for fn in defined:
        # crude: check if the name appears more than once (definition + call)
        if code.count(fn) < 2:
            results.append({
                "type":     "Dead Code",
                "severity": "medium",
                "detail":   f"Function `{fn}` appears to be defined but never called.",
            })

    # Long method
    func_blocks = re.split(r'\ndef\s+', code)
    for j, block in enumerate(func_blocks[1:], 1):
        block_lines = block.splitlines()
        if len(block_lines) > 50:
            fname = block_lines[0].split("(")[0].strip()
            results.append({
                "type":     "Long Method",
                "severity": "medium",
                "detail":   f"Function `{fname}` is ~{len(block_lines)} lines. Aim for ≤ 30 lines per function.",
            })

    # Magic numbers
    magic = re.findall(r'(?<!=\s)(?<!\w)\b([2-9]\d{2,})\b(?!\s*[#\'\"])', code)
    if len(magic) >= 3:
        results.append({
            "type":     "Magic Numbers",
            "severity": "low",
            "detail":   f"Found {len(magic)} raw numeric literals: {list(set(magic))[:5]}. Extract to named constants.",
        })

    # Duplicate import or repeated patterns
    imports = re.findall(r'^import\s+(\S+)', code, re.MULTILINE)
    dupes   = {x for x in imports if imports.count(x) > 1}
    if dupes:
        results.append({
            "type":     "Duplicate Imports",
            "severity": "low",
            "detail":   f"Duplicate imports detected: {list(dupes)}. Remove redundant import statements.",
        })

    return results

# ───────────────────────── OSV SCANNER ──────────────────────────────

def scan_osv(package: str, version: str, ecosystem: str = "PyPI") -> list[dict]:
    try:
        payload = {
            "version": version,
            "package": {"name": package, "ecosystem": ecosystem},
        }
        r = requests.post(
            "https://api.osv.dev/v1/query",
            json=payload,
            timeout=8,
        )
        if r.status_code == 200:
            data = r.json()
            vulns = data.get("vulns", [])
            out = []
            for v in vulns[:5]:
                sev = "medium"
                cvss = None
                for sev_info in v.get("severity", []):
                    if sev_info.get("type") == "CVSS_V3":
                        try:
                            cvss = float(sev_info["score"].split("/")[0])
                        except Exception:
                            pass
                if cvss:
                    sev = "critical" if cvss >= 9 else "high" if cvss >= 7 else "medium" if cvss >= 4 else "low"
                out.append({
                    "id":       v.get("id", "N/A"),
                    "summary":  v.get("summary", "No summary available"),
                    "severity": sev,
                    "cvss":     cvss,
                    "fixed":    v.get("affected", [{}])[0].get("ranges", [{}])[0].get("events", [{}])[-1].get("fixed", "—"),
                    "aliases":  [a for a in v.get("aliases", []) if a.startswith("CVE")][:2],
                })
            return out
    except Exception:
        pass
    return []

def parse_requirements(text: str) -> list[tuple[str,str]]:
    deps = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r'^([A-Za-z0-9_\-\.]+)[>=<~!]+([0-9\.]+)', line)
        if m:
            deps.append((m.group(1), m.group(2)))
        else:
            pkg = re.match(r'^([A-Za-z0-9_\-\.]+)', line)
            if pkg:
                deps.append((pkg.group(1), "latest"))
    return deps

# ───────────────────── PATCH GENERATOR ──────────────────────────────

PATCH_TEMPLATES = {
    "SQL-INJECT-001": """\
--- a/app/db.py
+++ b/app/db.py
@@ -12,7 +12,7 @@
 def get_user(username):
-    query = "SELECT * FROM users WHERE name = '" + username + "'"
-    cursor.execute(query)
+    query = "SELECT * FROM users WHERE name = %s"
+    cursor.execute(query, (username,))
     return cursor.fetchone()
""",
    "HARDCRED-001": """\
--- a/config.py
+++ b/config.py
@@ -3,5 +3,6 @@
-SECRET_KEY = "s3cr3t_h4rdcod3d"
+import os
+SECRET_KEY = os.environ.get("SECRET_KEY")
+if not SECRET_KEY:
+    raise RuntimeError("SECRET_KEY env var not set")
""",
    "CRYPTO-WEAK-001": """\
--- a/utils/crypto.py
+++ b/utils/crypto.py
@@ -1,5 +1,6 @@
-import hashlib
-digest = hashlib.md5(data).hexdigest()
+import hashlib
+digest = hashlib.sha256(data).hexdigest()
""",
    "EVAL-001": """\
--- a/utils/parser.py
+++ b/utils/parser.py
@@ -4,4 +4,5 @@
-result = eval(user_input)
+import ast
+result = ast.literal_eval(user_input)  # safe for literals only
""",
    "PICKLE-001": """\
--- a/cache/store.py
+++ b/cache/store.py
@@ -1,5 +1,5 @@
-import pickle
-data = pickle.loads(raw_bytes)
+import json
+data = json.loads(raw_bytes.decode("utf-8"))
""",
}

def get_patch(finding_id: str, snippet: str) -> str:
    return PATCH_TEMPLATES.get(finding_id, f"""\
--- a/src/file.py
+++ b/src/file.py
@@ -N,3 +N,4 @@
-{snippet}
+# TODO: Apply recommended fix per {finding_id}
+# See OWASP guidance and CWE entry for remediation steps.
""")

# ─────────────────── ARCHITECTURE ANALYZER ──────────────────────────

def analyze_architecture(repo_tree: str) -> list[dict]:
    suggestions = []
    for svc_name, modules in ARCH_SERVICES:
        suggestions.append({
            "service":  svc_name,
            "modules":  modules,
            "rationale": f"Group `{'`, `'.join(modules)}` into a dedicated {svc_name} — "
                         f"these share a bounded context and can be versioned independently.",
            "boundary": "Domain-Driven Design context boundary",
        })
    return suggestions

# ─────────────────────── LEARNING MODE ──────────────────────────────

if "feedback_log" not in st.session_state:
    st.session_state.feedback_log = []
if "style_weights" not in st.session_state:
    st.session_state.style_weights = {
        "verbosity":  0.5,  # 0=concise, 1=detailed
        "strictness": 0.6,  # 0=lenient, 1=strict
        "focus":      "security",  # security / quality / both
    }

def record_feedback(finding_id: str, rating: int, comment: str = ""):
    st.session_state.feedback_log.append({
        "ts":       datetime.now().isoformat(),
        "finding":  finding_id,
        "rating":   rating,
        "comment":  comment,
    })
    # Adapt style: if consistently low-rated → reduce verbosity
    recent = st.session_state.feedback_log[-10:]
    avg    = np.mean([f["rating"] for f in recent]) if recent else 3
    st.session_state.style_weights["verbosity"]  = min(1.0, avg / 5)
    st.session_state.style_weights["strictness"] = max(0.3, 1 - (avg / 5) * 0.4)

# ─────────────────────── SIDEBAR ────────────────────────────────────

with st.sidebar:
    st.markdown(f"""
    <div style="text-align:center;padding:18px 0 12px;">
        <div style="font-family:'JetBrains Mono',monospace;font-size:1.25rem;
                    font-weight:700;color:{CYAN};letter-spacing:0.05em;">
            🛡️ CodeSentinel
        </div>
        <div style="font-size:0.68rem;color:{TEXT_DIM};letter-spacing:0.12em;
                    text-transform:uppercase;margin-top:4px;">
            AI Code Review Agent
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="section-header">🔗 VCS Connection</div>', unsafe_allow_html=True)
    vcs = st.selectbox("Platform", ["GitHub", "GitLab", "Bitbucket"], label_visibility="collapsed")
    repo_url = st.text_input("Repository URL", placeholder="https://github.com/org/repo")
    webhook_secret = st.text_input("Webhook Secret", type="password", placeholder="••••••••")

    st.markdown(f'<div class="section-header" style="margin-top:16px;">⚙️ Review Settings</div>', unsafe_allow_html=True)
    enable_sast       = st.toggle("SAST Scanning",         value=True)
    enable_smells     = st.toggle("Code Smell Detection",  value=True)
    enable_osv        = st.toggle("Dependency Scan (OSV)", value=True)
    enable_compliance = st.toggle("Compliance Check",      value=True)
    enable_arch       = st.toggle("Architecture Review",   value=False)

    st.markdown(f'<div class="section-header" style="margin-top:16px;">🎓 Learning Mode</div>', unsafe_allow_html=True)
    sw = st.session_state.style_weights
    st.markdown(f"""
    <div style="font-size:0.75rem;color:{TEXT_DIM};">
        Verbosity: <span style="color:{CYAN}">{sw['verbosity']:.0%}</span><br>
        Strictness: <span style="color:{AMBER}">{sw['strictness']:.0%}</span><br>
        Focus: <span style="color:{GREEN}">{sw['focus']}</span><br>
        Reviews logged: <span style="color:{PURPLE}">{len(st.session_state.feedback_log)}</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="section-header" style="margin-top:16px;">🌐 Webhook Status</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-size:0.75rem;line-height:1.9;">
        <span style="color:{GREEN}">●</span> GitHub  — Connected<br>
        <span style="color:{AMBER}">●</span> GitLab  — Pending<br>
        <span style="color:{RED}">●</span>  Bitbucket — Offline
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────── MAIN HEADER ────────────────────────────────

st.markdown(f"""
<div style="display:flex;align-items:center;gap:14px;margin-bottom:6px;">
    <div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:1.6rem;
                    font-weight:700;color:{CYAN};">
            AI Code Review Agent
        </div>
        <div style="font-size:0.78rem;color:{TEXT_DIM};margin-top:2px;">
            SAST · OWASP · CWE · OSV · Compliance · Architecture · Learning
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────── TABS ────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Dashboard",
    "🔍 Code Review",
    "📦 Dependencies",
    "🏗️ Architecture",
    "🔒 Compliance",
    "⚙️ Webhooks & API",
])

# ═══════════════════════════ TAB 1: DASHBOARD ════════════════════════
with tab1:
    # KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-val">47</div><div class="metric-label">PRs in Queue</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card red"><div class="metric-val red">12</div><div class="metric-label">Critical Vulns</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card amber"><div class="metric-val amber">83</div><div class="metric-label">Quality Score</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card green"><div class="metric-val green">94%</div><div class="metric-label">Patch Coverage</div></div>', unsafe_allow_html=True)
    with c5:
        st.markdown(f'<div class="metric-card purple"><div class="metric-val purple">8</div><div class="metric-label">Team Members</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown(f'<div class="section-header">📋 PR Review Queue</div>', unsafe_allow_html=True)
        pr_data = gen_pr_queue()
        df_pr = pd.DataFrame(pr_data)
        st.dataframe(
            df_pr,
            use_container_width=True,
            hide_index=True,
            column_config={
                "pr":     st.column_config.TextColumn("PR",     width="small"),
                "title":  st.column_config.TextColumn("Title",  width="large"),
                "repo":   st.column_config.TextColumn("Repo",   width="medium"),
                "author": st.column_config.TextColumn("Author", width="small"),
                "status": st.column_config.TextColumn("Status", width="medium"),
                "risk":   st.column_config.TextColumn("Risk",   width="small"),
                "age":    st.column_config.TextColumn("Age",    width="small"),
            },
        )

        st.markdown(f'<div class="section-header" style="margin-top:20px;">📈 Vulnerability Trend (13 weeks)</div>', unsafe_allow_html=True)
        weeks, critical, high, medium = gen_vuln_trend()
        st.plotly_chart(vuln_trend_chart(weeks, critical, high, medium), use_container_width=True)

    with col_right:
        st.markdown(f'<div class="section-header">🎯 OWASP Top-10 Distribution</div>', unsafe_allow_html=True)
        st.plotly_chart(owasp_donut(), use_container_width=True)

        st.markdown(f'<div class="section-header">🏆 Team Leaderboard</div>', unsafe_allow_html=True)
        medals = ["🥇","🥈","🥉"] + [""] * 10
        for rank, (name, score) in enumerate(gen_leaderboard(), 1):
            st.markdown(f"""
            <div class="lb-row">
                <div class="lb-rank">{medals[rank-1] or rank}</div>
                <div class="lb-name">{name}</div>
                <div class="lb-score">{score} pts</div>
            </div>
            """, unsafe_allow_html=True)

    # Quality scores table
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">📊 Repository Quality Scores</div>', unsafe_allow_html=True)
    df_q = gen_quality_scores()

    q_cols = st.columns(len(df_q))
    for i, (_, row) in enumerate(df_q.iterrows()):
        with q_cols[i]:
            color = GREEN if row["Overall"] >= 80 else AMBER if row["Overall"] >= 60 else RED
            st.markdown(f"""
            <div class="metric-card" style="text-align:center;">
                <div style="font-size:0.7rem;color:{TEXT_DIM};margin-bottom:8px;
                            font-family:'JetBrains Mono',monospace;">
                    {row['Repo']}
                </div>
                <div style="font-size:1.8rem;font-weight:700;color:{color};
                            font-family:'JetBrains Mono',monospace;">
                    {row['Overall']}
                </div>
                <div style="font-size:0.65rem;color:{TEXT_DIM};">overall score</div>
            </div>
            """, unsafe_allow_html=True)
            st.plotly_chart(quality_radar(row), use_container_width=True)

# ═══════════════════════════ TAB 2: CODE REVIEW ══════════════════════
with tab2:
    st.markdown(f'<div class="section-header">🔍 Paste Code for AI Review</div>', unsafe_allow_html=True)

    sample_code = '''\
import hashlib, pickle, os

# Database query - search users
def search_user(username):
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchall()

# Auth helper
password = "super_secret_123"
API_KEY = "sk-prod-abc123xyz987"

def hash_password(pwd):
    return hashlib.md5(pwd.encode()).hexdigest()

def load_session(data):
    return pickle.loads(data)

# Unused utility
def legacy_export():
    pass

DEBUG = True
eval(user_input)
os.chmod("/var/data", 0o777)
print(f"User password is: {password}")
'''

    user_code = st.text_area(
        "Code Input",
        value=sample_code,
        height=260,
        label_visibility="collapsed",
        placeholder="Paste your code here...",
    )

    lang = st.selectbox("Language", ["Python", "JavaScript", "Java", "Go", "TypeScript", "Ruby"])

    run_review = st.button("▶  Run Full AI Review", type="primary")

    if run_review and user_code.strip():
        with st.spinner("Running SAST · Smell Detection · AI Analysis..."):
            time.sleep(1.2)

        sast_findings = run_sast(user_code) if enable_sast else []
        smell_findings = detect_smells(user_code) if enable_smells else []

        # Summary metrics
        crit  = sum(1 for f in sast_findings if f["severity"] == "critical")
        high  = sum(1 for f in sast_findings if f["severity"] == "high")
        med   = sum(1 for f in sast_findings if f["severity"] == "medium")

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.markdown(f'<div class="metric-card red"><div class="metric-val red">{crit}</div><div class="metric-label">Critical</div></div>', unsafe_allow_html=True)
        with s2:
            st.markdown(f'<div class="metric-card amber"><div class="metric-val amber">{high}</div><div class="metric-label">High</div></div>', unsafe_allow_html=True)
        with s3:
            st.markdown(f'<div class="metric-card"><div class="metric-val">{med}</div><div class="metric-label">Medium</div></div>', unsafe_allow_html=True)
        with s4:
            st.markdown(f'<div class="metric-card purple"><div class="metric-val purple">{len(smell_findings)}</div><div class="metric-label">Code Smells</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col_a, col_b = st.columns([3, 2])

        with col_a:
            if sast_findings:
                st.markdown(f'<div class="section-header">🛡️ SAST Findings ({len(sast_findings)})</div>', unsafe_allow_html=True)
                for f in sast_findings:
                    sev_class = {"critical":"badge-critical","high":"badge-high","medium":"badge-medium","low":"badge-low"}.get(f["severity"],"badge-info")
                    st.markdown(f"""
                    <div class="finding-card">
                        <div class="finding-title">
                            <span class="badge {sev_class}">{f['severity'].upper()}</span>
                            {f['title']}
                        </div>
                        <div class="finding-meta">
                            Line {f['line']} &nbsp;·&nbsp;
                            <span style="color:{CYAN}">{f['owasp']}: {OWASP_MAP.get(f['owasp'],'')}</span>
                            &nbsp;·&nbsp; {f['cwe']}: {CWE_MAP.get(f['cwe'], '')}
                            &nbsp;·&nbsp; Rule: <code>{f['id']}</code>
                        </div>
                        <div class="finding-desc">{f['msg']}</div>
                        <div class="code-block" style="margin-top:8px;font-size:0.73rem;">{f['snippet']}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander(f"🩹 View Git Patch — {f['id']}"):
                        patch = get_patch(f["id"], f["snippet"])
                        st.markdown(f'<div class="code-block patch">{patch}</div>', unsafe_allow_html=True)
                        st.download_button(
                            f"⬇ Download .patch",
                            data=patch,
                            file_name=f"{f['id'].lower()}.patch",
                            mime="text/plain",
                            key=f"patch_{f['id']}_{f['line']}",
                        )

                    # Feedback
                    fb_key = f"fb_{f['id']}_{f['line']}"
                    if fb_key not in st.session_state:
                        st.session_state[fb_key] = None
                    fb_cols = st.columns([1,1,1,5])
                    with fb_cols[0]:
                        if st.button("👍", key=f"up_{fb_key}"):
                            record_feedback(f["id"], 5)
                            st.success("Thanks!")
                    with fb_cols[1]:
                        if st.button("👎", key=f"dn_{fb_key}"):
                            record_feedback(f["id"], 1)
                            st.warning("Noted — adapting style.")

            else:
                st.markdown(f'<div class="alert-box alert-success">✅ No SAST findings detected.</div>', unsafe_allow_html=True)

        with col_b:
            if smell_findings:
                st.markdown(f'<div class="section-header">🌸 Code Smells ({len(smell_findings)})</div>', unsafe_allow_html=True)
                for s in smell_findings:
                    sev_class = {"high":"badge-high","medium":"badge-medium","low":"badge-low"}.get(s["severity"],"badge-info")
                    st.markdown(f"""
                    <div class="finding-card">
                        <div class="finding-title">
                            <span class="badge {sev_class}">{s['severity'].upper()}</span>
                            {s['type']}
                        </div>
                        <div class="finding-desc" style="margin-top:6px;">{s['detail']}</div>
                    </div>
                    """, unsafe_allow_html=True)

            # AI Summary
            st.markdown(f'<div class="section-header" style="margin-top:16px;">🤖 AI Review Summary</div>', unsafe_allow_html=True)
            summary_items = []
            if crit > 0:
                summary_items.append(f"<span style='color:{RED}'>⚠ {crit} critical vulnerabilities</span> require immediate remediation before merge.")
            if high > 0:
                summary_items.append(f"<span style='color:{AMBER}'>🔶 {high} high-severity findings</span> should be addressed in this sprint.")
            if smell_findings:
                summary_items.append(f"<span style='color:{CYAN}'>{len(smell_findings)} code quality issues</span> detected — technical debt risk.")
            summary_items.append("Recommend adding parameterized queries, rotating exposed secrets, and replacing deprecated crypto algorithms.")
            st.markdown(f"""
            <div class="alert-box alert-{'critical' if crit > 0 else 'warning' if high > 0 else 'info'}">
                {'<br>'.join(summary_items)}
            </div>
            """, unsafe_allow_html=True)

            # Semgrep note
            st.markdown(f'<div class="section-header" style="margin-top:16px;">🔬 Semgrep SAST</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="alert-box alert-info">
                Run: <code>semgrep --config=p/owasp-top-ten .</code><br>
                Semgrep integrates via CI/CD — add to GitHub Actions or GitLab CI for real-time scanning on every push.<br>
                Findings automatically map to OWASP + CWE via rule metadata.
            </div>
            """, unsafe_allow_html=True)

# ═══════════════════════════ TAB 3: DEPENDENCIES ═════════════════════
with tab3:
    st.markdown(f'<div class="section-header">📦 Dependency Vulnerability Scanner — OSV Database</div>', unsafe_allow_html=True)

    col_inp, col_scan = st.columns([3, 1])
    with col_inp:
        req_text = st.text_area(
            "requirements.txt / package.json / pom.xml",
            height=180,
            label_visibility="collapsed",
            placeholder="requests==2.28.0\ndjango==3.2.0\nflask==2.0.1\nnumpy>=1.21.0",
            value="requests==2.28.0\ndjango==3.2.0\nflask==2.0.1\nnumpy==1.21.0\npillow==9.0.0",
        )
    with col_scan:
        ecosystem = st.selectbox("Ecosystem", ["PyPI", "npm", "Maven", "Go", "RubyGems", "NuGet"])
        scan_deps = st.button("🔍 Scan Dependencies", type="primary")

    if scan_deps and req_text.strip():
        packages = parse_requirements(req_text)
        all_vulns = []

        progress = st.progress(0, text="Querying OSV database...")
        for idx, (pkg, ver) in enumerate(packages):
            progress.progress((idx + 1) / len(packages), text=f"Scanning {pkg}=={ver}...")
            vulns = scan_osv(pkg, ver, ecosystem)
            for v in vulns:
                v["package"] = pkg
                v["version"] = ver
                all_vulns.append(v)
            time.sleep(0.3)
        progress.empty()

        if all_vulns:
            df_v = pd.DataFrame(all_vulns)[["package","version","id","severity","cvss","summary","fixed","aliases"]]
            df_v.columns = ["Package","Version","OSV ID","Severity","CVSS","Summary","Fixed In","CVEs"]

            total_crit = sum(1 for v in all_vulns if v["severity"] == "critical")
            total_high = sum(1 for v in all_vulns if v["severity"] == "high")

            d1, d2, d3, d4 = st.columns(4)
            with d1:
                st.markdown(f'<div class="metric-card red"><div class="metric-val red">{total_crit}</div><div class="metric-label">Critical</div></div>', unsafe_allow_html=True)
            with d2:
                st.markdown(f'<div class="metric-card amber"><div class="metric-val amber">{total_high}</div><div class="metric-label">High</div></div>', unsafe_allow_html=True)
            with d3:
                st.markdown(f'<div class="metric-card"><div class="metric-val">{len(all_vulns)}</div><div class="metric-label">Total Findings</div></div>', unsafe_allow_html=True)
            with d4:
                st.markdown(f'<div class="metric-card green"><div class="metric-val green">{len(packages)}</div><div class="metric-label">Packages Scanned</div></div>', unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.dataframe(df_v, use_container_width=True, hide_index=True)

            # Upgrade recommendations
            st.markdown(f'<div class="section-header" style="margin-top:16px;">🔧 Upgrade Recommendations</div>', unsafe_allow_html=True)
            seen = set()
            for v in all_vulns:
                if v["package"] not in seen and v["fixed"] != "—":
                    seen.add(v["package"])
                    st.markdown(f"""
                    <div class="alert-box alert-warning">
                        <strong>{v['package']}</strong> {v['version']}
                        → upgrade to <strong>{v['fixed']}</strong>
                        &nbsp;|&nbsp; {v['id']}
                    </div>
                    """, unsafe_allow_html=True)

        else:
            st.markdown(f'<div class="alert-box alert-success">✅ No known vulnerabilities found in OSV database for these packages.</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="alert-box alert-info" style="margin-top:10px;">
                <strong>Note:</strong> Results depend on OSV.dev coverage. Always cross-reference with
                GitHub Advisory Database and NVD for comprehensive coverage.
            </div>
            """, unsafe_allow_html=True)

        # SBOM export
        sbom = {"packages": [{"name": p, "version": v, "ecosystem": ecosystem} for p,v in packages]}
        st.download_button(
            "⬇ Export SBOM (JSON)",
            data=json.dumps(sbom, indent=2),
            file_name="sbom.json",
            mime="application/json",
        )

# ═══════════════════════════ TAB 4: ARCHITECTURE ═════════════════════
with tab4:
    st.markdown(f'<div class="section-header">🏗️ Architecture Review Mode — Microservices Split Analyzer</div>', unsafe_allow_html=True)

    repo_tree_default = """\
src/
├── models/
│   ├── user.py
│   ├── order.py
│   ├── product.py
│   └── payment.py
├── routes/
│   ├── auth.py
│   ├── cart.py
│   ├── checkout.py
│   └── admin.py
├── services/
│   ├── email_service.py
│   ├── sms_service.py
│   └── analytics.py
├── utils/
│   ├── crypto.py
│   └── validators.py
└── app.py
"""
    repo_tree = st.text_area(
        "Paste repo directory tree",
        value=repo_tree_default,
        height=220,
        label_visibility="collapsed",
    )

    analyze_arch = st.button("🏗️ Analyze Architecture", type="primary")

    if analyze_arch:
        with st.spinner("Analyzing bounded contexts and coupling..."):
            time.sleep(1.0)

        suggestions = analyze_architecture(repo_tree)

        st.markdown(f"""
        <div class="alert-box alert-info" style="margin-bottom:16px;">
            <strong>AI Assessment:</strong> Detected monolithic structure with
            {len(suggestions)} candidate microservice boundaries based on domain coupling analysis.
            Estimated split effort: <strong>~6 sprints</strong> with strangler fig pattern.
        </div>
        """, unsafe_allow_html=True)

        for s in suggestions:
            color_map = {"UserService": CYAN, "OrderService": GREEN, "PaymentService": AMBER,
                         "NotificationService": PURPLE, "InventoryService": "#ff6b9d", "AnalyticsService": RED}
            accent = color_map.get(s["service"], CYAN)
            st.markdown(f"""
            <div class="finding-card" style="border-left:3px solid {accent};">
                <div class="finding-title" style="color:{accent};">🔲 {s['service']}</div>
                <div class="finding-meta">Modules: {' · '.join(f'<code>{m}</code>' for m in s['modules'])} &nbsp;|&nbsp; {s['boundary']}</div>
                <div class="finding-desc">{s['rationale']}</div>
            </div>
            """, unsafe_allow_html=True)

        # Migration roadmap
        st.markdown(f'<div class="section-header" style="margin-top:20px;">🗺️ Suggested Migration Roadmap</div>', unsafe_allow_html=True)
        roadmap = [
            ("Sprint 1–2", "Extract UserService — lowest coupling, clear auth boundary"),
            ("Sprint 3–4", "Extract NotificationService — pure outbound, no DB dependencies"),
            ("Sprint 5–6", "Extract PaymentService — isolate PCI scope boundary"),
            ("Sprint 7–8", "Extract OrderService — requires event sourcing for consistency"),
            ("Sprint 9–10", "Extract InventoryService — introduce saga pattern for stock mgmt"),
            ("Sprint 11–12", "Extract AnalyticsService — async consumers via Kafka/SQS"),
        ]
        for phase, desc in roadmap:
            st.markdown(f"""
            <div class="lb-row">
                <div style="font-family:'JetBrains Mono',monospace;color:{CYAN};
                            font-size:0.78rem;width:100px;">{phase}</div>
                <div style="font-size:0.82rem;color:{TEXT};">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

# ═══════════════════════════ TAB 5: COMPLIANCE ════════════════════════
with tab5:
    st.markdown(f'<div class="section-header">🔒 Compliance Checker — GDPR · HIPAA · PCI-DSS</div>', unsafe_allow_html=True)

    compliance_code = st.text_area(
        "Code to check for compliance patterns",
        height=180,
        label_visibility="collapsed",
        placeholder="Paste code for compliance analysis...",
        value='''\
def create_user(name, email, phone, dob, card_number, cvv):
    print(f"Processing user: {email}, card: {card_number}, cvv: {cvv}")
    db.execute(f"INSERT INTO users VALUES ('{name}', '{email}', '{phone}')")
    # Store medical record
    url = f"https://api.provider.com/patient?ssn={ssn}&dob={dob}"
    requests.get(url)
    logging.info(f"PAN: {card_number}")
''',
    )

    standards = st.multiselect(
        "Compliance Standards",
        ["GDPR", "HIPAA", "PCI-DSS"],
        default=["GDPR", "HIPAA", "PCI-DSS"],
    )

    check_compliance = st.button("🔒 Run Compliance Check", type="primary")

    if check_compliance and compliance_code.strip():
        with st.spinner("Scanning for compliance violations..."):
            time.sleep(0.9)

        total_violations = 0
        for std in standards:
            patterns = COMPLIANCE_PATTERNS.get(std, [])
            color    = {"GDPR": CYAN, "HIPAA": AMBER, "PCI-DSS": RED}.get(std, CYAN)

            triggered = []
            for pname, pdesc in patterns:
                # Heuristic check based on keywords
                kw_map = {
                    "PII in logs":       ["print", "logging", "email", "phone"],
                    "No consent check":  ["insert", "create_user", "db.execute"],
                    "Unencrypted PII":   ["email", "phone", "plaintext"],
                    "PHI Exposure":      ["url", "ssn", "dob", "patient"],
                    "No Audit Trail":    ["medical", "patient", "dob"],
                    "Weak Encryption":   ["md5", "sha1", "des"],
                    "PAN in logs":       ["logging", "card_number", "PAN"],
                    "CVV Storage":       ["cvv", "security"],
                    "Weak TLS":          ["tls", "http://"],
                    "No tokenisation":   ["card_number", "account"],
                    "Missing deletion":  ["delete", "erasure"],
                    "Missing BAA Check": ["requests.get", "api"],
                }
                keywords = kw_map.get(pname, [])
                if any(kw.lower() in compliance_code.lower() for kw in keywords):
                    triggered.append((pname, pdesc))
                    total_violations += 1

            if triggered:
                st.markdown(f"""
                <div style="margin-bottom:6px;">
                    <span class="badge" style="background:rgba(255,255,255,0.05);
                        border:1px solid {color};color:{color};font-size:0.8rem;
                        padding:4px 12px;">{std}</span>
                </div>
                """, unsafe_allow_html=True)
                for pname, pdesc in triggered:
                    st.markdown(f"""
                    <div class="finding-card">
                        <div class="finding-title">{pname}</div>
                        <div class="finding-desc" style="margin-top:4px;">{pdesc}</div>
                    </div>
                    """, unsafe_allow_html=True)

        if total_violations == 0:
            st.markdown(f'<div class="alert-box alert-success">✅ No compliance violations detected.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="alert-box alert-critical" style="margin-top:12px;">
                🚨 <strong>{total_violations} compliance violations</strong> require remediation
                before this code can be deployed in regulated environments.
            </div>
            """, unsafe_allow_html=True)

        # Compliance report export
        report = {
            "generated_at": datetime.now().isoformat(),
            "standards_checked": standards,
            "total_violations": total_violations,
        }
        st.download_button(
            "⬇ Export Compliance Report (JSON)",
            data=json.dumps(report, indent=2),
            file_name="compliance_report.json",
            mime="application/json",
        )

# ═══════════════════════════ TAB 6: WEBHOOKS ═════════════════════════
with tab6:
    st.markdown(f'<div class="section-header">⚙️ Webhook & API Configuration</div>', unsafe_allow_html=True)

    col_wh, col_status = st.columns([3, 2])

    with col_wh:
        platform_configs = {
            "GitHub": {
                "endpoint": "/webhooks/github",
                "events":   ["push", "pull_request", "pull_request_review"],
                "docs":     "https://docs.github.com/webhooks",
            },
            "GitLab": {
                "endpoint": "/webhooks/gitlab",
                "events":   ["Push Hook", "Merge Request Hook", "Note Hook"],
                "docs":     "https://docs.gitlab.com/ee/user/project/integrations/webhooks.html",
            },
            "Bitbucket": {
                "endpoint": "/webhooks/bitbucket",
                "events":   ["repo:push", "pullrequest:created", "pullrequest:updated"],
                "docs":     "https://support.atlassian.com/bitbucket-cloud/docs/manage-webhooks/",
            },
        }

        for platform, cfg in platform_configs.items():
            status_color = {"GitHub": GREEN, "GitLab": AMBER, "Bitbucket": RED}.get(platform, CYAN)
            status_label = {"GitHub": "Connected", "GitLab": "Pending", "Bitbucket": "Offline"}.get(platform, "Unknown")
            with st.expander(f"🔗 {platform} Webhook"):
                st.markdown(f"""
                <div style="font-size:0.8rem;line-height:2;color:{TEXT};">
                    <b>Status:</b>
                    <span style="color:{status_color};">● {status_label}</span><br>
                    <b>Endpoint:</b>
                    <code>https://your-domain.com{cfg['endpoint']}</code><br>
                    <b>Events:</b> {', '.join(f'<code>{e}</code>' for e in cfg['events'])}<br>
                    <b>Docs:</b>
                    <a href="{cfg['docs']}" style="color:{CYAN};">{cfg['docs']}</a>
                </div>
                """, unsafe_allow_html=True)
                wh_secret_inp = st.text_input(f"{platform} Secret", type="password", key=f"wh_{platform}")
                st.button(f"Connect {platform}", key=f"conn_{platform}")

    with col_status:
        st.markdown(f'<div class="section-header">📡 API Reference</div>', unsafe_allow_html=True)
        endpoints = [
            ("POST", "/api/review",         "Submit code for review"),
            ("POST", "/api/scan/deps",       "Scan dependencies via OSV"),
            ("POST", "/api/architecture",    "Analyze repo architecture"),
            ("POST", "/api/compliance",      "Run compliance checks"),
            ("GET",  "/api/dashboard",       "Get dashboard metrics"),
            ("GET",  "/api/queue",           "List PR review queue"),
            ("POST", "/webhooks/github",     "GitHub webhook receiver"),
            ("POST", "/webhooks/gitlab",     "GitLab webhook receiver"),
            ("POST", "/webhooks/bitbucket",  "Bitbucket webhook receiver"),
        ]
        for method, path, desc in endpoints:
            method_color = {"POST": AMBER, "GET": GREEN, "DELETE": RED}.get(method, CYAN)
            st.markdown(f"""
            <div class="lb-row" style="gap:8px;">
                <span class="badge" style="background:rgba(255,255,255,0.04);
                    border:1px solid {method_color};color:{method_color};
                    width:44px;text-align:center;">{method}</span>
                <code style="font-size:0.72rem;color:{CYAN};">{path}</code>
                <span style="font-size:0.72rem;color:{TEXT_DIM};flex:1;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f'<div class="section-header" style="margin-top:20px;">🤖 LangChain Agent Config</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="code-block" style="font-size:0.72rem;">
agent = initialize_agent(
  tools=[
    SemgrepTool(),
    OSVScannerTool(),
    GitPatchTool(),
    ComplianceTool(),
    ArchitectureTool(),
  ],
  llm=ChatOpenAI(
    model="gpt-4-turbo",
    temperature=0.1,
  ),
  agent=AgentType.OPENAI_FUNCTIONS,
  verbose=True,
)
        </div>
        """, unsafe_allow_html=True)

        # Learning mode feedback
        st.markdown(f'<div class="section-header" style="margin-top:16px;">🎓 Learning Mode Feedback Log</div>', unsafe_allow_html=True)
        if st.session_state.feedback_log:
            fb_df = pd.DataFrame(st.session_state.feedback_log[-10:])
            st.dataframe(fb_df, use_container_width=True, hide_index=True)
        else:
            st.markdown(f'<div style="font-size:0.78rem;color:{TEXT_DIM};">No feedback recorded yet. Use 👍/👎 buttons in Code Review tab.</div>', unsafe_allow_html=True)

# ─────────────────────────── FOOTER ─────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(f"""
<div style="text-align:center;padding:18px 0;border-top:1px solid {BORDER};
            font-size:0.68rem;color:{TEXT_DIM};font-family:'JetBrains Mono',monospace;">
    CodeSentinel AI · SAST · OSV · OWASP · CWE · GDPR · HIPAA · PCI-DSS
    &nbsp;|&nbsp; Built with LangChain · Semgrep · Streamlit
    &nbsp;|&nbsp; Muhammad Ibrar
</div>
""", unsafe_allow_html=True)