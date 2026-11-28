"""
generate_dashboard.py
=====================
PROJECT: Student Survey Data Quality Review
PURPOSE: Build an interactive HTML dashboard from the raw, cleaned,
         flagged, and data quality report CSV files.
"""

import json
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")

RAW_CSV = os.path.join(DATA_DIR, "raw_student_survey.csv")
CLEANED_CSV = os.path.join(DATA_DIR, "cleaned_student_survey.csv")
FLAGGED_CSV = os.path.join(DATA_DIR, "rejected_or_flagged_records.csv")
DQ_CSV = os.path.join(REPORTS_DIR, "data_quality_report.csv")
OUT_HTML = os.path.join(DASHBOARD_DIR, "dashboard.html")


def main():
    os.makedirs(DASHBOARD_DIR, exist_ok=True)

    df_raw = pd.read_csv(RAW_CSV)
    df_cleaned = pd.read_csv(CLEANED_CSV)
    df_flagged = pd.read_csv(FLAGGED_CSV)
    df_dq = pd.read_csv(DQ_CSV)

    # Compute missing values by column (raw)
    missing_raw = df_raw.isnull().sum()
    missing_cols = [
        {"column": col, "count": int(cnt)}
        for col, cnt in missing_raw.items()
        if cnt > 0
    ]

    # Compute invalid ratings count in raw
    tr_raw = pd.to_numeric(df_raw["Teaching_Rating"], errors="coerce")
    cfr_raw = pd.to_numeric(df_raw["Campus_Facilities_Rating"], errors="coerce")
    invalid_ratings_raw = int(
        ((tr_raw < 1) | (tr_raw > 5) | (cfr_raw < 1) | (cfr_raw > 5)).sum()
    )

    kpis = {
        "raw_count": int(len(df_raw)),
        "cleaned_count": int(len(df_cleaned)),
        "flagged_count": int(len(df_flagged)),
        "duplicates_removed": int(df_raw.duplicated().sum()),
        "missing_raw": int(df_raw.isnull().sum().sum()),
        "missing_cleaned": int(df_cleaned.isnull().sum().sum()),
        "invalid_ratings_raw": invalid_ratings_raw,
        "usable_pct": round(len(df_cleaned) / len(df_raw) * 100, 1),
    }

    cleaned_records = df_cleaned.fillna("Missing").to_dict(orient="records")
    flagged_records = df_flagged.fillna("Missing").to_dict(orient="records")
    dq_records = df_dq.to_dict(orient="records")

    payload = {
        "kpis": kpis,
        "missing_cols": missing_cols,
        "cleaned": cleaned_records,
        "flagged": flagged_records,
        "dq_report": dq_records,
    }

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Student Survey Data Quality Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #f4f6f9;
      --card: #ffffff;
      --primary: #1f4e79;
      --accent: #2e75b6;
      --green: #375623;
      --red: #c00000;
      --orange: #c55a11;
      --text: #1e293b;
      --muted: #64748b;
      --border: #e2e8f0;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    header {{
      background: linear-gradient(135deg, var(--primary), var(--accent));
      color: #fff;
      padding: 20px 32px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }}
    header h1 {{ font-size: 1.5rem; font-weight: 700; }}
    header p {{ font-size: 0.9rem; opacity: 0.9; }}
    .badge {{
      background: rgba(255,255,255,0.18);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
    }}
    .container {{ max-width: 1360px; margin: 0 auto; padding: 24px; }}
    .filters {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 20px;
      margin-bottom: 20px;
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      align-items: end;
    }}
    .filter-group {{ display: flex; flex-direction: column; gap: 4px; min-width: 180px; }}
    .filter-group label {{ font-size: 0.78rem; font-weight: 600; color: var(--muted); text-transform: uppercase; }}
    .filter-group select, .filter-group input {{
      padding: 8px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 0.9rem;
      background: #fff;
    }}
    button.reset-btn {{
      padding: 8px 16px;
      background: var(--primary);
      color: #fff;
      border: none;
      border-radius: 6px;
      cursor: pointer;
      font-weight: 600;
      font-size: 0.88rem;
    }}
    button.reset-btn:hover {{ background: var(--accent); }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .kpi-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      border-left: 4px solid var(--primary);
    }}
    .kpi-card.green {{ border-left-color: var(--green); }}
    .kpi-card.red {{ border-left-color: var(--red); }}
    .kpi-card.orange {{ border-left-color: var(--orange); }}
    .kpi-label {{ font-size: 0.8rem; color: var(--muted); font-weight: 600; }}
    .kpi-value {{ font-size: 1.8rem; font-weight: 700; margin-top: 4px; }}
    .kpi-sub {{ font-size: 0.78rem; color: var(--muted); margin-top: 2px; }}
    .charts-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
      gap: 20px;
      margin-bottom: 24px;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 18px 20px;
    }}
    .card h2 {{ font-size: 1.05rem; color: var(--primary); margin-bottom: 12px; }}
    .chart-box {{ position: relative; height: 290px; }}
    .tabs {{ display: flex; gap: 8px; margin-bottom: 12px; }}
    .tab-btn {{
      padding: 8px 14px;
      border: 1px solid var(--border);
      background: #f8fafc;
      border-radius: 6px;
      cursor: pointer;
      font-weight: 600;
      font-size: 0.85rem;
    }}
    .tab-btn.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
    .table-wrap {{ overflow-x: auto; max-height: 380px; overflow-y: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
    th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }}
    th {{ background: #f1f5f9; position: sticky; top: 0; z-index: 1; font-weight: 600; color: var(--primary); }}
    tr:hover {{ background: #f8fafc; }}
    .flag-pill {{
      background: #fee2e2;
      color: #991b1b;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.75rem;
      font-weight: 600;
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Student Survey Data Quality Review Dashboard</h1>
      <p>Interactive overview of raw vs. cleaned survey data (150 synthetic practice records)</p>
    </div>
    <span class="badge">SYNTHETIC PRACTICE DATA</span>
  </header>

  <div class="container">
    <div class="filters">
      <div class="filter-group">
        <label for="deptFilter">Department</label>
        <select id="deptFilter"><option value="ALL">All Departments</option></select>
      </div>
      <div class="filter-group">
        <label for="satFilter">Satisfaction Level</label>
        <select id="satFilter"><option value="ALL">All Levels</option></select>
      </div>
      <div class="filter-group">
        <label for="yearFilter">Year of Study</label>
        <select id="yearFilter"><option value="ALL">All Years</option></select>
      </div>
      <div class="filter-group">
        <label for="searchInput">Search Student ID / Feedback</label>
        <input id="searchInput" type="text" placeholder="e.g. STU0012 or practical" />
      </div>
      <button class="reset-btn" id="resetBtn">Reset Filters</button>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Original Raw Records</div>
        <div class="kpi-value" id="kpiRaw">0</div>
        <div class="kpi-sub">Synthetic survey responses</div>
      </div>
      <div class="kpi-card green">
        <div class="kpi-label">Cleaned Records (Filtered)</div>
        <div class="kpi-value" id="kpiCleaned">0</div>
        <div class="kpi-sub" id="kpiUsableSub">92.0% usable</div>
      </div>
      <div class="kpi-card orange">
        <div class="kpi-label">Flagged Records</div>
        <div class="kpi-value" id="kpiFlagged">0</div>
        <div class="kpi-sub">Invalid ratings / unparseable dates</div>
      </div>
      <div class="kpi-card red">
        <div class="kpi-label">Duplicates Removed</div>
        <div class="kpi-value" id="kpiDups">0</div>
        <div class="kpi-sub">Exact row copies</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Avg Teaching Rating</div>
        <div class="kpi-value" id="kpiTeachAvg">0.00</div>
        <div class="kpi-sub">Scale 1–5 (filtered cleaned)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Avg Campus Rating</div>
        <div class="kpi-value" id="kpiCampusAvg">0.00</div>
        <div class="kpi-sub">Scale 1–5 (filtered cleaned)</div>
      </div>
    </div>

    <div class="charts-grid">
      <div class="card">
        <h2>Data Quality: Before vs After Cleaning</h2>
        <div class="chart-box"><canvas id="qualityChart"></canvas></div>
      </div>
      <div class="card">
        <h2>Missing Values by Column (Raw Data)</h2>
        <div class="chart-box"><canvas id="missingChart"></canvas></div>
      </div>
      <div class="card">
        <h2>Department Distribution (Cleaned, Filtered)</h2>
        <div class="chart-box"><canvas id="deptChart"></canvas></div>
      </div>
      <div class="card">
        <h2>Satisfaction Level Distribution (Cleaned, Filtered)</h2>
        <div class="chart-box"><canvas id="satChart"></canvas></div>
      </div>
    </div>

    <div class="card">
      <div class="tabs">
        <button class="tab-btn active" data-tab="cleaned">Cleaned Records</button>
        <button class="tab-btn" data-tab="flagged">Flagged / Rejected Records</button>
        <button class="tab-btn" data-tab="dq">Data Quality Report</button>
      </div>
      <div class="table-wrap">
        <table id="dataTable"></table>
      </div>
    </div>
  </div>

  <script>
    const DATA = {json.dumps(payload)};

    const deptFilter = document.getElementById("deptFilter");
    const satFilter = document.getElementById("satFilter");
    const yearFilter = document.getElementById("yearFilter");
    const searchInput = document.getElementById("searchInput");
    const resetBtn = document.getElementById("resetBtn");
    const dataTable = document.getElementById("dataTable");
    let activeTab = "cleaned";

    // Populate filter dropdowns
    const depts = [...new Set(DATA.cleaned.map(r => r.Department))].sort();
    depts.forEach(d => {{
      const opt = document.createElement("option");
      opt.value = d; opt.textContent = d;
      deptFilter.appendChild(opt);
    }});

    const satOrder = ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very Dissatisfied"];
    satOrder.forEach(s => {{
      const opt = document.createElement("option");
      opt.value = s; opt.textContent = s;
      satFilter.appendChild(opt);
    }});

    const years = [...new Set(DATA.cleaned.map(r => String(r.Year_of_Study)))].sort();
    years.forEach(y => {{
      const opt = document.createElement("option");
      opt.value = y; opt.textContent = "Year " + parseInt(y, 10);
      yearFilter.appendChild(opt);
    }});

    // Static charts
    new Chart(document.getElementById("qualityChart"), {{
      type: "bar",
      data: {{
        labels: ["Missing Cells", "Duplicate Rows", "Invalid Ratings"],
        datasets: [
          {{
            label: "Before Cleaning",
            data: [DATA.kpis.missing_raw, DATA.kpis.duplicates_removed, DATA.kpis.invalid_ratings_raw],
            backgroundColor: "#c00000"
          }},
          {{
            label: "After Cleaning",
            data: [DATA.kpis.missing_cleaned, 0, 0],
            backgroundColor: "#375623"
          }}
        ]
      }},
      options: {{ responsive: true, maintainAspectRatio: false }}
    }});

    new Chart(document.getElementById("missingChart"), {{
      type: "bar",
      data: {{
        labels: DATA.missing_cols.map(m => m.column),
        datasets: [{{
          label: "Missing Count",
          data: DATA.missing_cols.map(m => m.count),
          backgroundColor: "#c55a11"
        }}]
      }},
      options: {{ indexAxis: "y", responsive: true, maintainAspectRatio: false }}
    }});

    const deptChart = new Chart(document.getElementById("deptChart"), {{
      type: "bar",
      data: {{ labels: [], datasets: [{{ label: "Students", data: [], backgroundColor: "#1f4e79" }}] }},
      options: {{ responsive: true, maintainAspectRatio: false }}
    }});

    const satChart = new Chart(document.getElementById("satChart"), {{
      type: "doughnut",
      data: {{
        labels: satOrder,
        datasets: [{{
          data: [],
          backgroundColor: ["#375623", "#70ad47", "#ffc000", "#ff7675", "#c00000"]
        }}]
      }},
      options: {{ responsive: true, maintainAspectRatio: false }}
    }});

    function getFilteredCleaned() {{
      const d = deptFilter.value;
      const s = satFilter.value;
      const y = yearFilter.value;
      const q = searchInput.value.trim().toLowerCase();
      return DATA.cleaned.filter(r => {{
        if (d !== "ALL" && r.Department !== d) return false;
        if (s !== "ALL" && r.Satisfaction_Level !== s) return false;
        if (y !== "ALL" && String(r.Year_of_Study) !== y) return false;
        if (q) {{
          const hay = (r.Student_ID + " " + r.Course_Feedback + " " + r.Department).toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});
    }}

    function renderTable(rows) {{
      if (!rows.length) {{
        dataTable.innerHTML = "<tbody><tr><td>No matching records found.</td></tr></tbody>";
        return;
      }}
      const cols = Object.keys(rows[0]);
      const thead = "<thead><tr>" + cols.map(c => `<th>${{c}}</th>`).join("") + "</tr></thead>";
      const tbody = "<tbody>" + rows.map(r => {{
        return "<tr>" + cols.map(c => {{
          const val = r[c];
          if (c === "Data_Issue_Flag") return `<td><span class="flag-pill">${{val}}</span></td>`;
          return `<td>${{val}}</td>`;
        }}).join("") + "</tr>";
      }}).join("") + "</tbody>";
      dataTable.innerHTML = thead + tbody;
    }}

    function updateDashboard() {{
      const filtered = getFilteredCleaned();

      document.getElementById("kpiRaw").textContent = DATA.kpis.raw_count;
      document.getElementById("kpiCleaned").textContent = filtered.length;
      document.getElementById("kpiUsableSub").textContent = `${{DATA.kpis.usable_pct}}% of raw (${{DATA.kpis.cleaned_count}} total cleaned)`;
      document.getElementById("kpiFlagged").textContent = DATA.kpis.flagged_count;
      document.getElementById("kpiDups").textContent = DATA.kpis.duplicates_removed;

      const avgTeach = filtered.length
        ? (filtered.reduce((a, r) => a + Number(r.Teaching_Rating), 0) / filtered.length).toFixed(2)
        : "0.00";
      const avgCampus = filtered.length
        ? (filtered.reduce((a, r) => a + Number(r.Campus_Facilities_Rating), 0) / filtered.length).toFixed(2)
        : "0.00";
      document.getElementById("kpiTeachAvg").textContent = avgTeach;
      document.getElementById("kpiCampusAvg").textContent = avgCampus;

      // Update department chart
      const deptCounts = {{}};
      depts.forEach(d => deptCounts[d] = 0);
      filtered.forEach(r => deptCounts[r.Department] = (deptCounts[r.Department] || 0) + 1);
      deptChart.data.labels = Object.keys(deptCounts);
      deptChart.data.datasets[0].data = Object.values(deptCounts);
      deptChart.update();

      // Update satisfaction chart
      const satCounts = {{}};
      satOrder.forEach(s => satCounts[s] = 0);
      filtered.forEach(r => satCounts[r.Satisfaction_Level] = (satCounts[r.Satisfaction_Level] || 0) + 1);
      satChart.data.datasets[0].data = satOrder.map(s => satCounts[s]);
      satChart.update();

      // Update table
      if (activeTab === "cleaned") renderTable(filtered);
      else if (activeTab === "flagged") renderTable(DATA.flagged);
      else renderTable(DATA.dq_report);
    }}

    deptFilter.addEventListener("change", updateDashboard);
    satFilter.addEventListener("change", updateDashboard);
    yearFilter.addEventListener("change", updateDashboard);
    searchInput.addEventListener("input", updateDashboard);
    resetBtn.addEventListener("click", () => {{
      deptFilter.value = "ALL";
      satFilter.value = "ALL";
      yearFilter.value = "ALL";
      searchInput.value = "";
      updateDashboard();
    }});

    document.querySelectorAll(".tab-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeTab = btn.dataset.tab;
        updateDashboard();
      }});
    }});

    updateDashboard();
  </script>
</body>
</html>
"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"✓ Interactive dashboard generated: {OUT_HTML}")


if __name__ == "__main__":
    main()
