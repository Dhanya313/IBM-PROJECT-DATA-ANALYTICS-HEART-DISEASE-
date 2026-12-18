"""
Builds heart_dashboard_756137.html
Reads both JSON files and inlines everything into a single self-contained HTML.
"""
import json, os, textwrap

BASE = 'd:\\IBM_MCA'

with open(os.path.join(BASE, 'heart_output', 'analysis_data.json'), 'r', encoding='utf-8') as f:
    AD = json.load(f)
with open(os.path.join(BASE, 'heart_output', 'extra_data.json'), 'r', encoding='utf-8') as f:
    ED = json.load(f)

# All charts merged
CHARTS = {**AD['charts'], **ED['charts']}

def img(key, alt=''):
    b64 = CHARTS.get(key, '')
    if not b64:
        return f'<div style="padding:20px;color:#999;text-align:center">Chart not found: {key}</div>'
    return f'<img src="data:image/png;base64,{b64}" alt="{alt}" style="width:100%;display:block;padding:6px">'

# Rows for embedding
ROWS_JSON = json.dumps(AD['rows'])

# Extended stats
ES = {r['col']: r for r in ED['ext_stats']}
STATS = {r['column']: r for r in AD['stats']}

def fmt(v):
    if isinstance(v, float) and v != int(v):
        return f'{v:.2f}'
    return str(v)

# Pivot table rows
def pivot_rows():
    rows = ''
    for r in ED['pivot_sex_disease']:
        sex = 'Female' if r['sex']==0 else 'Male'
        dis = 'Disease' if r['disease']==1 else 'No Disease'
        rows += f'<tr><td>{sex}</td><td>{dis}</td><td>{r["thalach"]}</td><td>{r["chol"]}</td><td>{r["oldpeak"]}</td></tr>\n'
    return rows

def pivot2_rows():
    rows = ''
    for r in ED['pivot_ageband_disease']:
        dis = 'Disease' if r['disease']==1 else 'No Disease'
        rows += f'<tr><td>{r["age_band"]}</td><td>{dis}</td><td>{r["mean"]}</td><td>{r["median"]}</td><td>{int(r["count"])}</td></tr>\n'
    return rows

# Spearman correlation string
def sp_rows():
    sp = ED['sp_with_disease']
    num_cols = ['age','trestbps','chol','thalach','oldpeak']
    rows = ''
    for col in num_cols:
        v = sp.get(col, 0)
        c = '#c0392b' if v > 0 else '#2a7ea0'
        rows += f'<tr><td>{col}</td><td style="color:{c};font-weight:700">{v:+.3f}</td></tr>\n'
    return rows

# Stat rows for extended table
def ext_stat_rows():
    rows = ''
    col_labels = {
        'age': 'Age (years)',
        'trestbps': 'Resting BP (mmHg)',
        'chol': 'Cholesterol (mg/dl)',
        'thalach': 'Max Heart Rate',
        'oldpeak': 'ST Depression',
    }
    for col in ['age','trestbps','chol','thalach','oldpeak']:
        e = ES[col]
        s = STATS[col]
        skew_cls = 'pos' if e['skew'] > 0 else 'neg'
        rows += f'''<tr>
            <td>{col_labels[col]}</td>
            <td>{e["mean"]}</td><td>{e["median"]}</td><td>{e["mode"]}</td>
            <td>{e["std"]}</td><td>{e["iqr"]}</td>
            <td><span class="skp {skew_cls}">{e["skew"]:+.3f}</span></td>
            <td>{e["kurt"]:+.3f}</td><td>{e["cv_pct"]}%</td>
            <td>{e["n_iqr_outliers"]}</td><td>{e["n_z_outliers"]}</td>
        </tr>\n'''
    return rows

HTML = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Heart Disease: Reading the Warning Signs</title>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;overflow:hidden}}
body{{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;font-size:14px;line-height:1.6;
     background:#f5f0eb;color:#2d2d2d;display:flex;flex-direction:column}}
.topbar{{background:linear-gradient(135deg,#6b4f7e,#9b6fa0 50%,#c084b8);color:#fff;
        padding:12px 28px;display:flex;align-items:center;justify-content:space-between;
        flex-shrink:0;box-shadow:0 2px 10px rgba(107,79,126,.25)}}
.topbar h1{{font-size:16px;font-weight:700}}
.topbar p{{font-size:11px;color:#f3d8f7;margin-top:1px}}
.topbar-badge{{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.35);
              border-radius:20px;padding:4px 14px;font-size:11px}}
.note-box{{background:#fef9e7;border:1px solid #f9d97e;border-left:5px solid #f4a261;
          border-radius:8px;padding:9px 14px;font-size:12px;color:#7a5200;margin-bottom:14px}}
.shell{{display:flex;flex:1;overflow:hidden}}
.nav-panel{{width:195px;flex-shrink:0;background:#ede6f5;border-right:1px solid #d8cce8;
           display:flex;flex-direction:column;padding:12px 0;overflow-y:auto}}
.nav-logo{{padding:0 14px 10px;font-size:10px;font-weight:700;color:#9b6fa0;text-transform:uppercase;
          letter-spacing:1px;border-bottom:1px solid #d8cce8;margin-bottom:8px}}
.nav-item{{display:flex;align-items:center;gap:8px;padding:8px 14px;cursor:pointer;
          border-radius:0 18px 18px 0;margin:2px 7px 2px 0;font-size:12px;color:#5a4060;
          transition:background .18s}}
.nav-item:hover{{background:#ddd0ee}}
.nav-item.active{{background:#c084b8;color:#fff;font-weight:600;box-shadow:0 2px 8px rgba(192,132,184,.35)}}
.nav-icon{{width:20px;height:20px;border-radius:4px;display:flex;align-items:center;
          justify-content:center;font-size:12px;flex-shrink:0;background:rgba(192,132,184,.2)}}
.nav-item.active .nav-icon{{background:rgba(255,255,255,.25)}}
.centre-panel{{flex:1;overflow-y:auto;padding:20px 24px;background:#faf7f4}}
.right-panel{{width:225px;flex-shrink:0;background:#f0ebf8;border-left:1px solid #d8cce8;
             overflow-y:auto;padding:14px 12px}}
.rp-title{{font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:1px;
          color:#9b6fa0;margin-bottom:10px;padding-bottom:7px;border-bottom:1px solid #d8cce8}}
.page{{display:none}}.page.active{{display:block}}
.sh{{font-size:16px;font-weight:700;color:#6b4f7e;margin-bottom:4px}}
.sub{{font-size:12px;color:#7a6080;margin-bottom:14px;line-height:1.5;max-width:680px}}
.hl{{background:linear-gradient(135deg,#f9f0ff,#fce9f5);border:1px solid #e2ccee;
     border-left:5px solid #c084b8;border-radius:9px;padding:11px 15px;margin-bottom:16px;
     font-size:12.5px;color:#4a3060;line-height:1.6}}
.hl strong{{color:#6b4f7e}}
.sec{{font-size:10.5px;font-weight:700;color:#9b6fa0;text-transform:uppercase;letter-spacing:.5px;margin-bottom:7px;margin-top:16px}}
.tw{{overflow-x:auto;border-radius:8px;border:1px solid #ddd0ee;box-shadow:0 2px 6px rgba(107,79,126,.07)}}
.ts{{max-height:255px;overflow-y:auto}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:12px}}
table thead{{position:sticky;top:0;z-index:2}}
table thead tr{{background:#6b4f7e;color:#fff}}
table thead th{{padding:7px 9px;text-align:center;white-space:nowrap;font-size:11px;font-weight:600}}
table thead th.th-num{{background:#3a8db5}}table thead th.th-cat{{background:#d4702a}}table thead th.th-tgt{{background:#2d9e5e}}
table tbody tr:nth-child(even){{background:#f9f4fe}}table tbody tr:hover{{background:#f0e6fa}}
table tbody td{{padding:5px 9px;text-align:center;border-bottom:1px solid #ece4f7;font-size:11.5px}}
td.tn{{color:#2a6fa0}}td.tc{{color:#b55820}}td.td{{color:#c0392b;font-weight:700}}td.th{{color:#2a8c52;font-weight:700}}
.sh2{{text-align:center;font-size:11px;color:#9b6fa0;padding:5px;background:#f7eefb;border-top:1px solid #ddd0ee}}
.leg{{display:flex;gap:14px;margin-bottom:10px;flex-wrap:wrap}}
.lp{{display:flex;align-items:center;gap:5px;font-size:11.5px;color:#5a4060}}
.ld{{width:11px;height:11px;border-radius:3px;flex-shrink:0}}
.cc-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px;margin-bottom:18px}}
.cc{{border-radius:7px;padding:8px 10px;border:1px solid;font-size:11.5px}}
.cc .cn{{font-weight:700;font-size:12px;margin-bottom:1px}}
.cc .ct{{font-size:9.5px;font-weight:600;text-transform:uppercase;letter-spacing:.4px;margin-bottom:3px;opacity:.7}}
.cc .cd{{color:#4a3a50;line-height:1.4;font-size:11px}}
.cc.num{{background:#e8f4f9;border-color:#9fd0e8}}.cc.num .cn{{color:#2a7ea0}}
.cc.cat{{background:#fef3ea;border-color:#f9c99e}}.cc.cat .cn{{color:#c0622a}}
.cc.tgt{{background:#eaf7ee;border-color:#9adbb4}}.cc.tgt .cn{{color:#2a8c52}}
.phase-row{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}}
.pb{{border-radius:9px;padding:12px 14px;border:1px solid}}
.pb.bef{{background:#fef3ea;border-color:#f9c99e}}.pb.bef h3{{color:#c0622a}}
.pb.aft{{background:#eaf7ee;border-color:#9adbb4}}.pb.aft h3{{color:#2a8c52}}
.pb h3{{font-size:12px;font-weight:700;margin-bottom:7px}}
.pi{{display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(0,0,0,.07);font-size:11.5px;color:#4a3060}}
.pi:last-child{{border:none}}.pi span:last-child{{font-weight:700}}
.csl{{list-style:none;margin-bottom:16px}}
.cs{{display:flex;gap:10px;align-items:flex-start;padding:9px 12px;background:#fff;border:1px solid #d8cce8;border-radius:7px;margin-bottom:6px}}
.csn{{width:22px;height:22px;border-radius:50%;color:#fff;font-size:10px;font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:1px}}
.csn.ok{{background:#2a8c52}}.csn.wn{{background:#d97706}}.csn.in{{background:#2a7ea0}}
.csh{{font-size:12px;font-weight:700;color:#6b4f7e;margin-bottom:2px}}
.csp{{font-size:11.5px;color:#4a3060;line-height:1.5}}
.badge{{display:inline-block;padding:1px 6px;border-radius:6px;font-size:10.5px;font-weight:700;margin-top:3px}}
.badge.ok{{background:#eaf7ee;color:#2a8c52;border:1px solid #9adbb4}}
.badge.wn{{background:#fef3ea;color:#c0622a;border:1px solid #f9c99e}}
.badge.in{{background:#e8f4f9;color:#2a7ea0;border:1px solid #9fd0e8}}
.mv-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:6px;margin-bottom:14px}}
.mvc{{background:#fff;border:1px solid #d8cce8;border-radius:5px;padding:5px 9px;font-size:11.5px;display:flex;justify-content:space-between;align-items:center}}
.mvc .mcl{{color:#5a4060;font-weight:600}}.mcv{{font-weight:700}}
.mcv.ok{{color:#2a8c52}}.mcv.bd{{color:#c0392b}}
.skp{{display:inline-block;padding:1px 5px;border-radius:6px;font-size:10.5px;font-weight:700}}
.skp.pos{{background:#fef3ea;color:#c0622a}}.skp.neg{{background:#e8f4f9;color:#2a7ea0}}
.corr-row{{display:flex;align-items:center;gap:8px;margin-bottom:6px}}
.corr-lbl{{width:180px;font-size:11.5px;color:#4a3060;flex-shrink:0}}
.corr-bw{{flex:1;height:14px;background:#e5e7eb;border-radius:3px;position:relative}}
.corr-b{{height:100%;border-radius:3px;position:absolute}}
.corr-v{{font-size:11px;font-weight:700;white-space:nowrap}}
.cg{{display:grid;grid-template-columns:repeat(auto-fit,minmax(400px,1fr));gap:14px}}
.card{{background:#fff;border:1px solid #d8cce8;border-radius:8px;overflow:hidden;box-shadow:0 2px 6px rgba(107,79,126,.07)}}
.card .ch{{background:#f0ebf8;padding:8px 12px;font-size:12px;font-weight:600;color:#6b4f7e;border-bottom:1px solid #d8cce8}}
.dsg{{display:grid;grid-template-columns:repeat(auto-fill,minmax(185px,1fr));gap:8px;margin-bottom:14px}}
.dsc{{background:#fff;border:1px solid #d8cce8;border-radius:7px;padding:10px 12px}}
.dsc .dcn{{font-size:11px;font-weight:700;color:#6b4f7e;margin-bottom:4px}}
.dscr{{display:flex;justify-content:space-between;font-size:11.5px;color:#4a3060;padding:2px 0;border-bottom:1px solid #ece4f7}}
.dscr:last-child{{border:none}}.dscr span:last-child{{font-weight:600;color:#2d2d2d}}
.di{{background:linear-gradient(135deg,#f9f0ff,#fce9f5);border:1px solid #e2ccee;border-left:4px solid #c084b8;border-radius:7px;padding:9px 13px;font-size:12px;color:#4a3060;margin-bottom:10px}}
.di strong{{color:#6b4f7e}}
.ig{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}
.ic{{background:#fff;border:1px solid #d8cce8;border-left:5px solid #c084b8;border-radius:8px;padding:12px 14px}}
.ic.r{{border-left-color:#e05252}}.ic.g{{border-left-color:#2a8c52}}.ic.a{{border-left-color:#d97706}}
.ic h4{{font-size:12.5px;font-weight:700;margin-bottom:3px;color:#6b4f7e}}
.ic p{{font-size:11.5px;color:#4a3060}}.ic strong{{color:#6b4f7e}}
.rank{{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;font-size:12px;font-weight:700;background:#6b4f7e;color:#fff;flex-shrink:0;margin-right:9px}}
.rank-row{{display:flex;align-items:flex-start;padding:11px 13px;background:#fff;border:1px solid #d8cce8;border-radius:8px;margin-bottom:9px}}
.rank-body h4{{font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px}}
.rank-body p{{font-size:11.5px;color:#4a3060;line-height:1.5}}
.rank-body .sw{{font-size:11.5px;color:#2a8c52;font-weight:600;margin-top:4px}}
.rpc{{background:#fff;border:1px solid #d8cce8;border-radius:8px;padding:10px 12px;margin-bottom:10px}}
.rpc .rl{{font-size:10px;color:#9b6fa0;font-weight:600;text-transform:uppercase;letter-spacing:.4px;margin-bottom:5px}}
.rpc .rv{{font-size:18px;font-weight:700;color:#6b4f7e;line-height:1.1}}
.rpc .rs{{font-size:10px;color:#9b6fa0;margin-top:2px}}
.rml{{list-style:none}}
.rml li{{display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #ece4f7;font-size:11px;color:#4a3060}}
.rml li:last-child{{border:none}}.rml li span:last-child{{font-weight:700;color:#6b4f7e}}
.pill{{display:inline-block;border-radius:8px;padding:1px 6px;font-size:10px;font-weight:600;margin:2px}}
.pill.b{{background:#e8f4f9;color:#2a7ea0;border:1px solid #9fd0e8}}
.pill.o{{background:#fef3ea;color:#c0622a;border:1px solid #f9c99e}}
.pill.g{{background:#eaf7ee;color:#2a8c52;border:1px solid #9adbb4}}
.pill.r{{background:#fceaea;color:#c0392b;border:1px solid #f4a0a0}}
.pill.a{{background:#fef9e7;color:#b7770d;border:1px solid #f9d97e}}
.km-g{{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:9px}}
.km{{background:#fff;border:1px solid #d8cce8;border-radius:6px;padding:8px 8px 6px;text-align:center}}
.km .kv{{font-size:16px;font-weight:700;color:#6b4f7e}}
.km .kv.r{{color:#c0392b}}.km .kv.g{{color:#2a8c52}}.km .kv.b{{color:#2a7ea0}}
.km .kl{{font-size:9.5px;color:#9b6fa0;margin-top:1px}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:11px;margin-bottom:12px}}
.g3{{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-bottom:12px}}
.profile-card{{background:#fff;border:1px solid #c084b8;border-radius:9px;padding:12px;margin-bottom:12px}}
.profile-card .pc-title{{font-size:11px;font-weight:700;color:#6b4f7e;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px;padding-bottom:5px;border-bottom:1px solid #ddd0ee}}
.pc-row{{display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px solid #f0eaf8;font-size:10.5px}}
.pc-row:last-child{{border:none}}.pc-row span:first-child{{color:#9b6fa0}}.pc-row span:last-child{{color:#2d2d2d;font-weight:600;text-align:right;max-width:140px;word-break:break-word}}
.footer{{text-align:center;font-size:10.5px;color:#9b8aa0;border-top:1px solid #d8cce8;padding:7px 0;background:#ede6f5;flex-shrink:0}}
/* interactive table filter */
#tbl-filter{{width:100%;padding:5px 9px;border:1px solid #d8cce8;border-radius:6px;font-size:12px;margin-bottom:8px;background:#fff;color:#2d2d2d}}
</style>
</head>
<body>

<div class="topbar">
  <div>
    <h1>&#9829; Heart Disease: Reading the Warning Signs</h1>
    <p>Which clinical measurements differ most between patients with and without heart disease &nbsp;|&nbsp; 302 patients &nbsp;|&nbsp; 14 features</p>
  </div>
  <div class="topbar-badge">heart.csv &nbsp;·&nbsp; Kaggle &nbsp;·&nbsp; 18-12-2026</div>
</div>

<div class="shell">
<!-- NAV -->
<nav class="nav-panel">
  <div class="nav-logo">Navigation</div>
  <div class="nav-item active"  onclick="go('data')">      <div class="nav-icon">&#128196;</div> The Data</div>
  <div class="nav-item"         onclick="go('cleaning')">  <div class="nav-icon">&#10024;</div> Cleaning</div>
  <div class="nav-item"         onclick="go('dist')">      <div class="nav-icon">&#128208;</div> Distribution</div>
  <div class="nav-item"         onclick="go('stats')">     <div class="nav-icon">&#128202;</div> Statistics</div>
  <div class="nav-item"         onclick="go('corr')">      <div class="nav-icon">&#128279;</div> Correlation</div>
  <div class="nav-item"         onclick="go('advanced')">  <div class="nav-icon">&#128300;</div> Advanced</div>
  <div class="nav-item"         onclick="go('charts')">    <div class="nav-icon">&#128200;</div> Key Charts</div>
  <div class="nav-item"         onclick="go('model')">     <div class="nav-icon">&#129302;</div> Modelling</div>
  <div class="nav-item"         onclick="go('insights')">  <div class="nav-icon">&#128161;</div> Insights</div>
  <div class="nav-item"         onclick="go('conclusion')"><div class="nav-icon">&#127919;</div> Conclusion</div>
</nav>

<!-- CENTRE -->
<main class="centre-panel">

<!-- PAGE: THE DATA -->
<div class="page active" id="page-data">
  <div class="sh">&#128196; The Data</div>
  <div class="sub">302 unique patient records from a cardiology study. 13 clinical attributes + 1 outcome variable. <strong>disease = 1 − target</strong> (target=0 → disease=1).</div>
  <div class="hl"><strong>Highlights of this section:</strong> This dataset originates from the UCI Heart Disease repository, shared on Kaggle. Each row represents a single patient visit. The goal is to identify which measurements best distinguish patients who have heart disease from those who do not.</div>

  <div class="sec">Dataset Identity</div>
  <div class="g2">
    <div class="dsc"><div class="dcn">Primary Key</div>
      <div class="dscr"><span>Key type</span><span>Implicit row index (no ID column)</span></div>
      <div class="dscr"><span>Unique rows after dedup</span><span>302</span></div>
      <div class="dscr"><span>Duplicate rows removed</span><span>723 (70.5%)</span></div>
    </div>
    <div class="dsc"><div class="dcn">Coverage</div>
      <div class="dscr"><span>Time period</span><span>Retrospective clinical data</span></div>
      <div class="dscr"><span>Geographic scope</span><span>Not specified (UCI / Cleveland)</span></div>
      <div class="dscr"><span>Population</span><span>Patients referred for cardiac evaluation</span></div>
    </div>
  </div>

  <div class="sec">3 Research Questions</div>
  <div class="ig" style="margin-bottom:16px">
    <div class="ic r"><h4>Q1</h4><p>Which clinical measurement best separates patients with and without heart disease?</p></div>
    <div class="ic a"><h4>Q2</h4><p>Does disease risk increase with age, and which age group is most at risk?</p></div>
    <div class="ic g"><h4>Q3</h4><p>Can a simple logistic model using only 4 features accurately predict heart disease?</p></div>
    <div class="ic"><h4>Q4</h4><p>Are cholesterol and fasting blood sugar actually useful predictors — or is their reputation overstated?</p></div>
    <div class="ic a"><h4>Q5</h4><p>How does exercise response (thalach, oldpeak, exang) compare between groups?</p></div>
  </div>

  <div class="sec">Data Dictionary — 14 Columns</div>
  <div class="cc-grid">
    <div class="cc num"><div class="cn">age</div><div class="ct">&#9679; Numerical</div><div class="cd">Patient age in years (29–77).</div></div>
    <div class="cc cat"><div class="cn">sex</div><div class="ct">&#9679; Categorical</div><div class="cd">1=Male, 0=Female.</div></div>
    <div class="cc cat"><div class="cn">cp</div><div class="ct">&#9679; Categorical</div><div class="cd">Chest pain: 0=Typical Angina, 1=Atypical, 2=Non-Anginal, 3=Asymptomatic.</div></div>
    <div class="cc num"><div class="cn">trestbps</div><div class="ct">&#9679; Numerical</div><div class="cd">Resting blood pressure on admission (mmHg).</div></div>
    <div class="cc num"><div class="cn">chol</div><div class="ct">&#9679; Numerical</div><div class="cd">Serum cholesterol (mg/dl). &gt;240 considered high.</div></div>
    <div class="cc cat"><div class="cn">fbs</div><div class="ct">&#9679; Categorical</div><div class="cd">Fasting blood sugar &gt;120 mg/dl: 1=Yes, 0=No.</div></div>
    <div class="cc cat"><div class="cn">restecg</div><div class="ct">&#9679; Categorical</div><div class="cd">Resting ECG: 0=Normal, 1=ST-T abnorm, 2=LV hypertrophy.</div></div>
    <div class="cc num"><div class="cn">thalach</div><div class="ct">&#9679; Numerical</div><div class="cd">Max heart rate achieved during stress test (bpm).</div></div>
    <div class="cc cat"><div class="cn">exang</div><div class="ct">&#9679; Categorical</div><div class="cd">Exercise-induced angina: 1=Yes, 0=No.</div></div>
    <div class="cc num"><div class="cn">oldpeak</div><div class="ct">&#9679; Numerical</div><div class="cd">ST depression induced by exercise vs rest.</div></div>
    <div class="cc cat"><div class="cn">slope</div><div class="ct">&#9679; Categorical</div><div class="cd">ST segment slope: 0=Down, 1=Flat, 2=Up.</div></div>
    <div class="cc cat"><div class="cn">ca</div><div class="ct">&#9679; Categorical</div><div class="cd">Major vessels coloured by fluoroscopy (0–3). ca=4 → mode=0.</div></div>
    <div class="cc cat"><div class="cn">thal</div><div class="ct">&#9679; Categorical</div><div class="cd">Thalassemia: 1=Normal, 2=Fixed, 3=Reversable. thal=0 → mode=2.</div></div>
    <div class="cc tgt"><div class="cn">target / disease</div><div class="ct">&#9679; Target</div><div class="cd"><strong>disease = 1 − target.</strong> disease=1 → Heart Disease, disease=0 → No Disease.</div></div>
  </div>

  <div class="sec">Dataset — 302 Rows (7 visible · scroll to see all · filter by typing)</div>
  <input id="tbl-filter" type="text" placeholder="Filter rows (e.g. age > 60 or type any value)…" oninput="filterTable(this.value)">
  <div class="tw"><div class="ts"><table>
    <thead><tr>
      <th style="background:#555">#</th>
      <th class="th-num">age</th><th class="th-cat">sex</th><th class="th-cat">cp</th>
      <th class="th-num">trestbps</th><th class="th-num">chol</th><th class="th-cat">fbs</th>
      <th class="th-cat">restecg</th><th class="th-num">thalach</th><th class="th-cat">exang</th>
      <th class="th-num">oldpeak</th><th class="th-cat">slope</th><th class="th-cat">ca</th>
      <th class="th-cat">thal</th><th class="th-tgt">disease</th>
    </tr></thead>
    <tbody id="tb-data"></tbody>
  </table></div><div class="sh2" id="data-hint">Loading…</div></div>
</div>

<!-- PAGE: CLEANING -->
<div class="page" id="page-cleaning">
  <div class="sh">&#10024; Data Cleaning</div>
  <div class="sub">Exactly what was wrong, what was fixed, and what remained the same.</div>
  <div class="hl"><strong>Highlights of this section:</strong> The raw file had 1,025 rows but 723 (70.5%) were exact duplicates — an unusually high proportion suggesting the data was augmented or mis-exported. After deduplication and imputing 6 invalid codes, 302 clean records remain with zero missing values.</div>

  <div class="note-box">&#9888; <strong>Duplicate inflation:</strong> Training any model on the raw 1,025 rows would artificially inflate accuracy because the same patient records appear multiple times in both train and test splits. Always deduplicate first.</div>

  <div class="sec">Before vs After</div>
  <div class="phase-row">
    <div class="pb bef"><h3>&#9888; Before Cleaning (1,025 rows)</h3>
      <div class="pi"><span>Total rows</span><span>1,025</span></div>
      <div class="pi"><span>Duplicate rows</span><span style="color:#c0392b">723 (70.5%)</span></div>
      <div class="pi"><span>NaN values</span><span>0</span></div>
      <div class="pi"><span>Invalid ca=4</span><span style="color:#d97706">4 cells</span></div>
      <div class="pi"><span>Invalid thal=0</span><span style="color:#d97706">2 cells</span></div>
    </div>
    <div class="pb aft"><h3>&#10003; After Cleaning (302 rows)</h3>
      <div class="pi"><span>Total rows</span><span style="color:#2a8c52">302</span></div>
      <div class="pi"><span>Duplicates</span><span style="color:#2a8c52">0</span></div>
      <div class="pi"><span>NaN values</span><span style="color:#2a8c52">0</span></div>
      <div class="pi"><span>ca imputed → mode=0</span><span style="color:#2a8c52">4 cells fixed</span></div>
      <div class="pi"><span>thal imputed → mode=2</span><span style="color:#2a8c52">2 cells fixed</span></div>
    </div>
  </div>

  <div class="sec">Cleaning Log</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>#</th><th>Problem</th><th>Fix Applied</th><th>Rows Affected</th><th>Status</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>Exact duplicate rows across all 14 columns</td><td>pandas drop_duplicates() — keep first occurrence</td><td>723 rows removed</td><td><span class="pill a">&#9888; Fixed</span></td></tr>
      <tr><td>2</td><td>ca=4 is not a valid code (valid: 0–3 per UCI)</td><td>Set to NaN → fill with mode (mode_ca = 0)</td><td>4 cells</td><td><span class="pill a">&#9888; Imputed</span></td></tr>
      <tr><td>3</td><td>thal=0 is not a valid code (valid: 1–3 per UCI)</td><td>Set to NaN → fill with mode (mode_thal = 2)</td><td>2 cells</td><td><span class="pill a">&#9888; Imputed</span></td></tr>
      <tr><td>4</td><td>Missing values (NaN after raw load)</td><td>None needed after steps above</td><td>0</td><td><span class="pill g">&#10003; Clean</span></td></tr>
      <tr><td>5</td><td>Infinite values (±∞)</td><td>None found</td><td>0</td><td><span class="pill g">&#10003; Clean</span></td></tr>
      <tr><td>6</td><td>Label encoding: target=0 is disease</td><td>Added disease = 1 − target column</td><td>All 302 rows</td><td><span class="pill in">&#9432; Labelled</span></td></tr>
    </tbody>
  </table></div>

  <div class="sec">Missing Values per Column (Post-Cleaning)</div>
  <div class="mv-grid">
    {''.join(f'<div class="mvc"><span class="mcl">{c}</span><span class="mcv ok">0</span></div>' for c in ['age','sex','cp','trestbps','chol','fbs','restecg','thalach','exang','oldpeak','slope','ca','thal','target'])}
  </div>

  <div class="sec">Cleaned Dataset — All 302 Rows (7 visible · scroll)</div>
  <div class="tw"><div class="ts"><table>
    <thead><tr>
      <th style="background:#555">#</th>
      <th class="th-num">age</th><th class="th-cat">sex</th><th class="th-cat">cp</th>
      <th class="th-num">trestbps</th><th class="th-num">chol</th><th class="th-cat">fbs</th>
      <th class="th-cat">restecg</th><th class="th-num">thalach</th><th class="th-cat">exang</th>
      <th class="th-num">oldpeak</th><th class="th-cat">slope</th><th class="th-cat">ca</th>
      <th class="th-cat">thal</th><th class="th-tgt">disease</th>
    </tr></thead>
    <tbody id="tb-clean"></tbody>
  </table></div><div class="sh2">&#8593; Scroll to see all 302 cleaned rows &#8595;</div></div>
</div>

<!-- PAGE: DISTRIBUTION -->
<div class="page" id="page-dist">
  <div class="sh">&#128208; Distribution</div>
  <div class="sub">Shape, skewness, outliers and group differences across all numerical and categorical columns.</div>
  <div class="hl"><strong>Highlights of this section:</strong> Cholesterol and oldpeak are right-skewed; log-transforming reduces skew significantly. thalach separates disease vs no-disease patients most visibly in the box plot. The 60–69 age band has the highest disease rate (60%).</div>

  <div class="sec">Numerical Distribution (Histogram + Box by Disease Status)</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">All Numerical Columns — Histogram + Box Plot</div>{img('distribution','Distribution dashboard')}</div>

  <div class="sec">Distribution Summary Table</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Column</th><th>Mean</th><th>Median</th><th>Mode</th><th>SD</th><th>IQR</th><th>Skew</th><th>Kurtosis</th><th>CV%</th><th>IQR Outliers</th><th>Z-score&gt;3</th></tr></thead>
    <tbody>{ext_stat_rows()}</tbody>
  </table></div>

  <div class="sec">Log Transform: Before vs After</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Log Transform — chol and oldpeak (skew reduction)</div>{img('log_transform','Log transform')}</div>

  <div class="sec">Q-Q Plots (Normality Check)</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Q-Q Plots vs Normal Distribution</div>{img('qq','QQ plots')}</div>

  <div class="sec">Outlier Summary</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Outlier Counts: IQR (1.5×) vs Z-score (&gt;3)</div>{img('outliers','Outliers')}</div>

  <div class="sec">Categorical Column Distributions</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Categorical Columns by Disease Status</div>{img('cat_dist','Categorical dist')}</div>

  <div class="sec">Age Bands &amp; Risk Groups</div>
  <div class="card" style="margin-bottom:12px"><div class="ch">Disease Rate % by Age Band</div>{img('age_bands','Age bands')}</div>
  <div class="tw"><table>
    <thead><tr><th>Age Band</th><th>Total</th><th>Disease</th><th>Disease %</th><th>Risk Group</th></tr></thead>
    <tbody>
      <tr><td>&lt;40</td><td>15</td><td>4</td><td>26.7%</td><td><span class="pill g">Low</span></td></tr>
      <tr><td>40–49</td><td>72</td><td>22</td><td>30.6%</td><td><span class="pill g">Low</span></td></tr>
      <tr><td>50–59</td><td>125</td><td>60</td><td>48.0%</td><td><span class="pill a">Moderate</span></td></tr>
      <tr><td>60–69</td><td>80</td><td>48</td><td>60.0%</td><td><span class="pill r">High &#9888;</span></td></tr>
      <tr><td>70+</td><td>10</td><td>4</td><td>40.0%</td><td><span class="pill a">Moderate (n=10)</span></td></tr>
    </tbody>
  </table></div>
</div>

<!-- PAGE: STATISTICS -->
<div class="page" id="page-stats">
  <div class="sh">&#128202; Statistics</div>
  <div class="sub">Group comparisons, hypothesis tests, effect sizes, confidence intervals, bootstrap and permutation testing.</div>
  <div class="hl"><strong>Highlights of this section:</strong> thalach and oldpeak have the largest effect sizes (Cohen's d ≈ ±0.93–0.95) — these are the primary warning signs. Cholesterol is NOT significant (p=0.158). Fasting blood sugar is NOT significant (p=0.761). Bootstrap CI and permutation test both confirm thalach's group difference is real.</div>

  <div class="sec">Group Summary + t-Tests (Disease n=138 · No Disease n=164)</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Column</th><th>All Mean</th><th>Disease Mean</th><th>No-Disease Mean</th><th>95% CI</th><th>t-stat</th><th>p-value</th><th>Cohen's d</th><th>Sig?</th></tr></thead>
    <tbody>
      <tr><td>age</td><td>54.42</td><td>56.60</td><td>52.59</td><td>[53.40, 55.44]</td><td>3.934</td><td>0.0001</td><td>0.454 (medium)</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>trestbps</td><td>131.6</td><td>134.4</td><td>129.3</td><td>[129.62, 133.58]</td><td>2.561</td><td>0.011</td><td>0.296 (small)</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>chol</td><td>246.5</td><td>251.1</td><td>242.6</td><td>[240.66, 252.34]</td><td>1.415</td><td>0.158</td><td>0.163 (trivial)</td><td><span class="pill r">No ★</span></td></tr>
      <tr><td>thalach</td><td>149.6</td><td>139.1</td><td>158.4</td><td>[147.0, 152.2]</td><td>-8.015</td><td>&lt;0.001</td><td>-0.926 (large)</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>oldpeak</td><td>1.04</td><td>1.59</td><td>0.59</td><td>[0.91, 1.17]</td><td>8.229</td><td>&lt;0.001</td><td>0.951 (large)</td><td><span class="pill g">Yes</span></td></tr>
    </tbody>
  </table></div>
  <div class="note-box">★ <strong>Non-significant result:</strong> Cholesterol (p=0.158, d=0.163) and fasting blood sugar (chi² p=0.761, V=0.017) are <strong>not statistically significant predictors</strong> in this dataset despite public perception.</div>

  <div class="sec">Chi-Square + Cramér's V — Categorical vs Disease</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Feature</th><th>Chi² p-value</th><th>Cramér's V</th><th>Effect</th><th>Significant?</th></tr></thead>
    <tbody>
      <tr><td>thal</td><td>&lt;0.001</td><td>0.527</td><td>Large</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>cp</td><td>&lt;0.001</td><td>0.518</td><td>Large</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>ca</td><td>&lt;0.001</td><td>0.494</td><td>Large</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>exang</td><td>&lt;0.001</td><td>0.429</td><td>Medium-Large</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>slope</td><td>&lt;0.001</td><td>0.394</td><td>Medium</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>sex</td><td>&lt;0.001</td><td>0.276</td><td>Small-Med</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>restecg</td><td>0.008</td><td>0.179</td><td>Small</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>fbs</td><td>0.761</td><td>0.017</td><td>Negligible</td><td><span class="pill r">No ★</span></td></tr>
    </tbody>
  </table></div>

  <div class="sec">Bootstrap &amp; Permutation Tests</div>
  <div class="g2">
    <div class="dsc"><div class="dcn">Bootstrap CI — mean thalach (disease group, 2000 resamples)</div>
      <div class="dscr"><span>Observed mean</span><span>139.10 bpm</span></div>
      <div class="dscr"><span>Bootstrap 95% CI</span><span>[135.26, 142.95]</span></div>
      <div class="dscr"><span>Conclusion</span><span>95% confident true mean is 135–143 bpm</span></div>
    </div>
    <div class="dsc"><div class="dcn">Permutation Test — thalach difference (5000 shuffles)</div>
      <div class="dscr"><span>Observed difference</span><span>-19.28 bpm</span></div>
      <div class="dscr"><span>Permutation p-value</span><span>&lt;0.001</span></div>
      <div class="dscr"><span>Conclusion</span><span>Difference is NOT due to chance</span></div>
    </div>
  </div>

  <div class="sec">Pivot Table 1 — Mean thalach, chol, oldpeak by Sex × Disease</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Sex</th><th>Disease Status</th><th>Mean thalach</th><th>Mean chol</th><th>Mean oldpeak</th></tr></thead>
    <tbody>{pivot_rows()}</tbody>
  </table></div>

  <div class="sec">Pivot Table 2 — thalach by Age Band × Disease</div>
  <div class="tw" style="margin-bottom:12px"><table>
    <thead><tr><th>Age Band</th><th>Disease Status</th><th>Mean thalach</th><th>Median thalach</th><th>Count</th></tr></thead>
    <tbody>{pivot2_rows()}</tbody>
  </table></div>
  <div class="card"><div class="ch">Pivot Chart — Mean thalach by Sex × Disease</div>{img('pivot_thalach','Pivot chart')}</div>
</div>

<!-- PAGE: CORRELATION -->
<div class="page" id="page-corr">
  <div class="sh">&#128279; Correlation</div>
  <div class="sub">Pearson and Spearman correlations, top 10 pairs, Cramér's V, multicollinearity (VIF), and "not causation" note.</div>
  <div class="hl"><strong>Highlights of this section:</strong> thalach has the strongest negative association with disease (Spearman ρ = −0.43); oldpeak has the strongest positive association (+0.42). All VIF values are below 2 — no multicollinearity concern. Correlation does not imply causation.</div>

  <div class="note-box">&#128204; <strong>Correlation ≠ Causation.</strong> A higher max heart rate is associated with absence of disease, but it does not cause health. Disease patients may already be on medications that limit heart rate, or their condition limits cardiac output. These are statistical associations only.</div>

  <div class="sec">Pearson vs Spearman — Correlation with Disease</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Column</th><th>Pearson r</th><th>Spearman ρ</th><th>Direction (disease=1)</th><th>Strength</th></tr></thead>
    <tbody>
      <tr><td>thalach</td><td>-0.420</td><td>-0.426</td><td>Higher HR → less likely disease</td><td>Moderate</td></tr>
      <tr><td>oldpeak</td><td>+0.429</td><td>+0.420</td><td>More ST depression → more likely disease</td><td>Moderate</td></tr>
      <tr><td>age</td><td>+0.221</td><td>+0.235</td><td>Older → more likely disease</td><td>Weak</td></tr>
      <tr><td>trestbps</td><td>+0.146</td><td>+0.123</td><td>Higher BP → more likely disease</td><td>Very Weak</td></tr>
      <tr><td>chol</td><td>+0.081</td><td>+0.117</td><td>Weak, inconsistent</td><td>Negligible</td></tr>
    </tbody>
  </table></div>

  <div class="sec">Spearman Correlation Heatmap</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Spearman Correlation Heatmap</div>{img('spearman_heatmap','Spearman heatmap')}</div>

  <div class="sec">Pearson Correlation Heatmap</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Pearson Correlation Heatmap</div>{img('corr','Pearson heatmap')}</div>

  <div class="sec">Top 10 Correlated Pairs</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Top 10 Correlated Variable Pairs (Pearson)</div>{img('top_pairs','Top pairs')}</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Pair</th><th>Pearson r</th><th>p-value</th><th>Sig?</th></tr></thead>
    <tbody>
      <tr><td>oldpeak ↔ disease</td><td>+0.429</td><td>&lt;0.001</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>thalach ↔ disease</td><td>-0.420</td><td>&lt;0.001</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>age ↔ thalach</td><td>-0.395</td><td>&lt;0.001</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>thalach ↔ oldpeak</td><td>-0.342</td><td>&lt;0.001</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>age ↔ trestbps</td><td>+0.283</td><td>&lt;0.001</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>age ↔ disease</td><td>+0.221</td><td>0.0001</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>age ↔ chol</td><td>+0.207</td><td>0.0003</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>age ↔ oldpeak</td><td>+0.206</td><td>0.0003</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>trestbps ↔ oldpeak</td><td>+0.195</td><td>0.0007</td><td><span class="pill g">Yes</span></td></tr>
      <tr><td>trestbps ↔ disease</td><td>+0.146</td><td>0.011</td><td><span class="pill g">Yes</span></td></tr>
    </tbody>
  </table></div>

  <div class="sec">Cramér's V — Categorical vs Disease</div>
  <div class="tw" style="margin-bottom:14px"><table>
    <thead><tr><th>Feature</th><th>Cramér's V</th><th>p-value</th><th>Strength</th></tr></thead>
    <tbody>
      <tr><td>thal</td><td>0.527</td><td>&lt;0.001</td><td><span class="pill r">Large</span></td></tr>
      <tr><td>cp</td><td>0.518</td><td>&lt;0.001</td><td><span class="pill r">Large</span></td></tr>
      <tr><td>ca</td><td>0.494</td><td>&lt;0.001</td><td><span class="pill r">Large</span></td></tr>
      <tr><td>exang</td><td>0.429</td><td>&lt;0.001</td><td><span class="pill a">Medium-Large</span></td></tr>
      <tr><td>slope</td><td>0.394</td><td>&lt;0.001</td><td><span class="pill a">Medium</span></td></tr>
      <tr><td>sex</td><td>0.276</td><td>&lt;0.001</td><td><span class="pill a">Small-Med</span></td></tr>
      <tr><td>restecg</td><td>0.179</td><td>0.008</td><td><span class="pill b">Small</span></td></tr>
      <tr><td>fbs</td><td>0.017</td><td>0.761</td><td><span class="pill g">Negligible (NS)</span></td></tr>
    </tbody>
  </table></div>

  <div class="sec">Multicollinearity — Variance Inflation Factor (VIF)</div>
  <div class="card" style="margin-bottom:12px"><div class="ch">VIF — All values below 2 (no multicollinearity concern)</div>{img('vif','VIF chart')}</div>
  <div class="note-box">&#10003; VIF &lt; 5 for all features. No multicollinearity issue. The 4 regression features (thalach, oldpeak, age, cp) can be used together safely.</div>
</div>

<!-- PAGE: ADVANCED -->
<div class="page" id="page-advanced">
  <div class="sh">&#128300; Advanced Analysis</div>
  <div class="sub">Pair plot, 3 scatter plots, numeric-vs-category, stratified sampling, and coefficient of variation.</div>
  <div class="hl"><strong>Highlights of this section:</strong> The pair plot confirms that thalach and oldpeak are the clearest pair-wise separators. The stratified sample shows disease proportion is not uniform across age bands — the 60–69 group is disproportionately affected. CV shows thalach and oldpeak have the highest variability.</div>

  <div class="sec">Pair Plot — Disease vs No Disease</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Pair Plot — All Numerical Columns (Red=Disease · Blue=No Disease)</div>{img('pair_plot','Pair plot')}</div>

  <div class="sec">3 Scatter Plots</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">age vs thalach · oldpeak vs thalach · age vs oldpeak</div>{img('scatter3','Scatter plots')}</div>

  <div class="sec">Numeric vs Category — Box Plots</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">thalach &amp; oldpeak by Sex and Chest Pain Type</div>{img('num_vs_cat','Numeric vs cat')}</div>

  <div class="sec">Stratified Sample — Disease Proportion by Age Band</div>
  <div class="card" style="margin-bottom:14px"><div class="ch">Stratified Sample: Disease Proportion by Age Band</div>{img('stratified','Stratified sample')}</div>

  <div class="sec">Coefficient of Variation</div>
  <div class="card"><div class="ch">CV (%) — Numerical Columns (higher = more relative variability)</div>{img('cv','CV chart')}</div>
</div>

<!-- PAGE: KEY CHARTS -->
<div class="page" id="page-charts">
  <div class="sh">&#128200; Key Charts</div>
  <div class="sub">Core charts generated by Python matplotlib. Red = Disease · Blue = No Disease.</div>
  <div class="hl"><strong>Highlights of this section:</strong> The scatter plot (age vs thalach) shows the strongest visual group separation. No-disease patients (blue) cluster at higher max heart rates. Asymptomatic chest pain (cp=3) is the dominant category for disease patients — a clinical paradox.</div>
  <div class="cg">
    <div class="card"><div class="ch">Age Distribution</div>{img('age_dist','Age dist')}</div>
    <div class="card"><div class="ch">Chest Pain Type vs Disease</div>{img('cp_target','CP chart')}</div>
    <div class="card"><div class="ch">Cholesterol Box Plot</div>{img('chol_box','Chol box')}</div>
    <div class="card"><div class="ch">Age vs Max Heart Rate (Scatter)</div>{img('scatter','Scatter')}</div>
  </div>
</div>

<!-- PAGE: MODELLING -->
<div class="page" id="page-model">
  <div class="sh">&#129302; Logistic Regression Model</div>
  <div class="sub">A 4-feature logistic regression built from scratch using numpy gradient descent to predict disease.</div>
  <div class="hl"><strong>Highlights of this section:</strong> Using only thalach, oldpeak, age and cp — the model achieves 78.2% accuracy (F1=0.808). Note: training on the raw 1,025 rows with duplicates would artificially inflate accuracy to ~90% because duplicate test rows were already seen in training. Only deduplicated data was used here.</div>

  <div class="sec">Model Performance</div>
  <div class="g3" style="margin-bottom:14px">
    <div class="dsc"><div class="dcn">Accuracy</div><div class="dscr"><span>Correct</span><span style="color:#2a8c52;font-weight:700;font-size:17px">78.2%</span></div><div class="dscr"><span>236/302</span><span></span></div></div>
    <div class="dsc"><div class="dcn">Precision (No Disease)</div><div class="dscr"><span>When predicted healthy</span><span style="font-weight:700">0.772</span></div></div>
    <div class="dsc"><div class="dcn">Recall (No Disease)</div><div class="dscr"><span>Catching all healthy</span><span style="font-weight:700">0.848</span></div></div>
    <div class="dsc"><div class="dcn">F1 Score</div><div class="dscr"><span>Harmonic P&amp;R</span><span style="font-weight:700">0.808</span></div></div>
    <div class="dsc"><div class="dcn">Features</div><div class="dscr"><span>thalach, oldpeak</span><span></span></div><div class="dscr"><span>age, cp</span><span>standardised</span></div></div>
    <div class="dsc"><div class="dcn">Method</div><div class="dscr"><span>Gradient descent</span><span>lr=0.5, 2000 iters</span></div></div>
  </div>

  <div class="sec">Confusion Matrix</div>
  <div class="card" style="margin-bottom:14px;max-width:380px"><div class="ch">Confusion Matrix (Accuracy 78.2%)</div>{img('confusion','Confusion matrix')}</div>
  <div class="tw" style="margin-bottom:12px;max-width:500px"><table>
    <thead><tr><th></th><th>Pred: Disease</th><th>Pred: No Disease</th></tr></thead>
    <tbody>
      <tr><td><strong>Actual Disease</strong></td><td style="background:#fceaea;font-weight:700;color:#c0392b">97 (TN*)</td><td style="background:#fff3cd;color:#856404">41 (FN** — missed disease)</td></tr>
      <tr><td><strong>Actual No Disease</strong></td><td style="background:#fff3cd;color:#856404">25 (FP)</td><td style="background:#eaf7ee;font-weight:700;color:#2a8c52">139 (TP)</td></tr>
    </tbody>
  </table></div>
  <div class="note-box">** <strong>41 false negatives</strong> — these are disease patients the model predicted as healthy. In a clinical context, false negatives (missed disease) are more dangerous than false positives. Lowering the classification threshold from 0.5 to 0.35–0.40 would catch more of these at the cost of some false alarms.</div>
  <div class="note-box">&#9888; <strong>How duplicates inflate accuracy:</strong> Training a model on the raw 1,025 rows (with 723 duplicates) would inflate accuracy to ~90% because the same patient records appear in both the training set and the test set. The 78.2% accuracy here was computed on the deduplicated 302 rows — a more honest estimate.</div>

  <div class="sec">Feature Coefficients</div>
  <div class="card" style="margin-bottom:12px"><div class="ch">Logistic Regression Coefficients (standardised)</div>{img('lr_coefs','LR coefs')}</div>
  <div class="tw"><table>
    <thead><tr><th>Feature</th><th>Coefficient</th><th>Direction</th><th>Interpretation</th></tr></thead>
    <tbody>
      <tr><td>oldpeak</td><td>+0.9849</td><td>→ Disease</td><td>Higher ST depression → predicts disease</td></tr>
      <tr><td>age</td><td>+0.1913</td><td>→ Disease</td><td>Older age → weakly predicts disease</td></tr>
      <tr><td>thalach</td><td>-0.5221</td><td>→ No Disease</td><td>Higher max HR → predicts no disease</td></tr>
      <tr><td>cp</td><td>-0.9345</td><td>→ No Disease</td><td>Asymptomatic chest pain → predicts no disease</td></tr>
    </tbody>
  </table></div>
</div>

<!-- PAGE: INSIGHTS -->
<div class="page" id="page-insights">
  <div class="sh">&#128161; Ranked Insights</div>
  <div class="sub">5 insights ranked by effect size, each with supporting chart and "so what" for clinical or analytical action.</div>
  <div class="hl"><strong>Highlights of this section:</strong> The five findings below are ordered by statistical strength (Cohen's d or Cramér's V). They form the narrative core of this project. The last insight is a deliberate null result — cholesterol is not a useful predictor here.</div>

  <div class="rank-row"><div class="rank">1</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">ST Depression (oldpeak) — Strongest Overall Predictor (d = 0.95)</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">Disease patients: mean oldpeak 1.59 vs 0.59 for healthy. t-test p&lt;0.001. Permutation p&lt;0.001. Logistic regression assigns it the largest coefficient (+0.98).</p>
    <p style="font-size:11.5px;color:#2a8c52;font-weight:600;margin-top:4px">&#128204; So what: ST depression is the single most reliable numerical warning sign. Any screening tool must include it.</p>
  </div></div>

  <div class="rank-row"><div class="rank">2</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">Max Heart Rate (thalach) — Strongest Positive Predictor (d = -0.93)</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">Disease patients achieve 139.1 bpm vs 158.4 bpm (healthy). Bootstrap 95% CI: [135.3, 143.0]. Spearman ρ = −0.43 with disease.</p>
    <p style="font-size:11.5px;color:#2a8c52;font-weight:600;margin-top:4px">&#128204; So what: Patients who cannot achieve a high max heart rate under stress are at significantly higher risk. Stress testing is crucial.</p>
  </div></div>

  <div class="rank-row"><div class="rank">3</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">Thalassemia (thal) &amp; Chest Pain (cp) — Strongest Categorical Signals (V ≈ 0.52–0.53)</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">thal and cp have the highest Cramér's V of all features (0.527 and 0.518, both p&lt;0.001). Reversable defect (thal=3) and asymptomatic cp (cp=3) dominate the disease group.</p>
    <p style="font-size:11.5px;color:#2a8c52;font-weight:600;margin-top:4px">&#128204; So what: Include thal and cp in any predictive model. Asymptomatic patients should not be dismissed — they are the highest-risk group.</p>
  </div></div>

  <div class="rank-row"><div class="rank">4</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">Age 60–69 Has 60% Disease Rate — Peak Risk Band</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">Disease rate rises from 26.7% (under 40) to 60.0% (60–69). t-test for age: p=0.0001, Cohen's d=0.454. The 70+ group has only 10 patients — insufficient to draw firm conclusions.</p>
    <p style="font-size:11.5px;color:#2a8c52;font-weight:600;margin-top:4px">&#128204; So what: Cardiac screening should be intensified for the 60–69 cohort. Even under-40s have a 26.7% rate — disease is not exclusively an age problem.</p>
  </div></div>

  <div class="rank-row"><div class="rank">5</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">Cholesterol &amp; Fasting Blood Sugar Are NOT Significant (Null Result)</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">Chol: t-test p=0.158, Cohen's d=0.163. fbs: chi² p=0.761, Cramér's V=0.017. Neither distinguishes disease from non-disease. The logistic model excludes both from its top-4 features.</p>
    <p style="font-size:11.5px;color:#2a8c52;font-weight:600;margin-top:4px">&#128204; So what: Do not rely on cholesterol or blood sugar as sole screening indicators. ECG-based features (thalach, oldpeak, slope, exang) carry far more signal.</p>
  </div></div>
</div>

<!-- PAGE: CONCLUSION -->
<div class="page" id="page-conclusion">
  <div class="sh">&#127919; Conclusion</div>
  <div class="sub">Plain-English summary, limitations, next steps, and 2 actionable recommendations.</div>
  <div class="hl"><strong>Highlights of this section:</strong> The analysis clearly answers all 5 research questions. The two strongest warning signs are ST depression (oldpeak) and max heart rate (thalach). A 4-feature logistic model achieves 78.2% accuracy. Cholesterol is not useful alone.</div>

  <div class="sec">Plain-English Conclusion</div>
  <div class="di">
    Analysis of <strong>302 unique cardiac patients</strong> (after removing 723 duplicates from 1,025 raw rows) reveals that <strong>heart disease (disease=1) is present in 138 patients (45.7%)</strong>. The two strongest numerical warning signs are <strong>ST depression during exercise (oldpeak)</strong> and <strong>maximum heart rate achieved in a stress test (thalach)</strong>, both with large effect sizes (Cohen's d ≈ ±0.93–0.95) and confirmed by bootstrap and permutation testing. Among clinical categories, <strong>thalassemia type and chest pain type</strong> are the strongest categorical predictors (Cramér's V ≈ 0.52–0.53). A simple 4-feature logistic regression achieves <strong>78.2% accuracy</strong> (F1 = 0.808), suggesting these features carry genuine and practical predictive value. <strong>Cholesterol and fasting blood sugar — commonly cited risk factors — showed no statistical significance</strong> in this dataset (p=0.158 and p=0.761 respectively). The most dangerous model failure is the <strong>41 false negatives</strong> — disease patients incorrectly predicted as healthy; lowering the classification threshold would reduce these.
  </div>

  <div class="sec">Limitations</div>
  <ul style="font-size:12px;color:#4a3060;line-height:2;padding-left:18px;margin-bottom:14px">
    <li><strong>Heavy duplication:</strong> 70.5% of the raw file were duplicates — source quality must be investigated before clinical use.</li>
    <li><strong>Small sample:</strong> Only 302 unique rows; results may not generalise to broader populations.</li>
    <li><strong>No train/test split:</strong> The logistic model was evaluated on training data — accuracy figures are optimistic.</li>
    <li><strong>No temporal data:</strong> Cross-sectional snapshot only; no follow-up data available.</li>
    <li><strong>Missing context:</strong> Medication, ethnicity and comorbidities are absent, limiting clinical interpretation.</li>
    <li><strong>Correlation only:</strong> No causal mechanism is established. All findings are associative.</li>
  </ul>

  <div class="sec">Next Steps</div>
  <ul style="font-size:12px;color:#4a3060;line-height:2;padding-left:18px;margin-bottom:14px">
    <li>Obtain the original un-duplicated dataset from UCI and re-run the full analysis.</li>
    <li>Apply a proper 80/20 train/test split with stratification before reporting accuracy.</li>
    <li>Test tree-based models (Random Forest, XGBoost) which handle mixed feature types better.</li>
    <li>Lower the classification threshold from 0.5 to 0.35–0.40 to catch more disease patients (reduce false negatives).</li>
    <li>Investigate the 41 false negatives — do they share any common clinical subtype?</li>
  </ul>

  <div class="sec">2 Recommendations</div>
  <div class="rank-row"><div class="rank">R1</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">Prioritise ECG-based measurements in screening</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">thalach, oldpeak, slope, and exang — all ECG-derived — collectively account for the strongest predictors. Any clinical decision-support tool should weight these above cholesterol or resting blood pressure alone.</p>
  </div></div>
  <div class="rank-row"><div class="rank">R2</div><div style="flex:1">
    <h4 style="font-size:12.5px;font-weight:700;color:#6b4f7e;margin-bottom:3px">Focus proactive screening on the 60–69 age group</h4>
    <p style="font-size:11.5px;color:#4a3060;line-height:1.5">With a 60% disease rate in this cohort, patients aged 60–69 represent the highest-yield target for proactive cardiac stress testing. A targeted programme for this group would likely improve early detection rates.</p>
  </div></div>
</div>

</main>

<!-- RIGHT PANEL -->
<aside class="right-panel" id="right-panel">
  <div class="rp-title">My Profile</div>
  <div class="profile-card">
    <div class="pc-title">Student</div>
    <div class="pc-row"><span>Name</span><span>U Dhanya Chandrashekar</span></div>
    <div class="pc-row"><span>Register No.</span><span>26250213</span></div>
    <div class="pc-row"><span>Class</span><span>MCA 'A' 1st Year</span></div>
    <div class="pc-row"><span>University</span><span>St Aloysius Deemed to be University</span></div>
    <div class="pc-row"><span>Date</span><span>18-12-2026</span></div>
  </div>
  <div class="profile-card">
    <div class="pc-title">Project</div>
    <div class="pc-row"><span>Title</span><span>Heart disease: reading the warning signs</span></div>
    <div class="pc-row"><span>Description</span><span>Which clinical measurements differ most between patients with and without heart disease</span></div>
  </div>
  <div class="profile-card">
    <div class="pc-title">Dataset</div>
    <div class="pc-row"><span>Source</span><span>Kaggle</span></div>
    <div class="pc-row"><span>URL</span><span><a href="https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset" target="_blank" style="color:#9b6fa0;font-size:10px;word-break:break-all">kaggle.com/…/heart-disease-dataset</a></span></div>
    <div class="pc-row"><span>Rows (raw)</span><span>1,025</span></div>
    <div class="pc-row"><span>Rows (clean)</span><span>302</span></div>
    <div class="pc-row"><span>Features</span><span>14</span></div>
  </div>
  <div class="rp-title" style="margin-top:14px">Section Summary</div>
  <div id="rp-content"></div>
</aside>
</div>

<div class="footer">
  Heart Disease: Reading the Warning Signs &nbsp;|&nbsp; U Dhanya Chandrashekar · 26250213 · MCA 'A' · St Aloysius Deemed to be University · 18-12-2026 &nbsp;|&nbsp; Kaggle Dataset
</div>

<script>
// ════ INLINE DATA ════
const ROWS = {ROWS_JSON};

function renderTable(id, rows) {{
  const tb = document.getElementById(id);
  if (!tb) return;
  let h = '';
  rows.forEach((r, i) => {{
    const dis = 1 - r.target;
    const dc = dis===1 ? 'td' : 'th';
    const dl = dis===1 ? '1 &#9829;' : '0';
    h += `<tr><td style="color:#9b6fa0;font-weight:600;font-size:10px">${{i+1}}</td>
      <td class="tn">${{r.age}}</td><td class="tc">${{r.sex}}</td><td class="tc">${{r.cp}}</td>
      <td class="tn">${{r.trestbps}}</td><td class="tn">${{r.chol}}</td><td class="tc">${{r.fbs}}</td>
      <td class="tc">${{r.restecg}}</td><td class="tn">${{r.thalach}}</td><td class="tc">${{r.exang}}</td>
      <td class="tn">${{r.oldpeak}}</td><td class="tc">${{r.slope}}</td><td class="tc">${{r.ca}}</td>
      <td class="tc">${{r.thal}}</td><td class="${{dc}}">${{dl}}</td></tr>`;
  }});
  tb.innerHTML = h;
}}

renderTable('tb-data', ROWS);
renderTable('tb-clean', ROWS);
document.getElementById('data-hint').textContent = '\\u2191 Scroll to see all 302 rows \\u2193';

function filterTable(val) {{
  const tb = document.getElementById('tb-data');
  if (!val.trim()) {{ renderTable('tb-data', ROWS); return; }}
  const v = val.toLowerCase();
  const filtered = ROWS.filter(r => Object.values(r).some(x => String(x).includes(val)));
  renderTable('tb-data', filtered);
  document.getElementById('data-hint').textContent = 'Showing ' + filtered.length + ' of 302 rows';
}}

// ════ SECTION SUMMARIES ════
const RP_CONTENT = {{
  data:`<div class="rpc"><div class="rl">Quick Facts</div><ul class="rml">
    <li><span>Rows (clean)</span><span>302</span></li>
    <li><span>Disease (=1)</span><span>138 (45.7%)</span></li>
    <li><span>No Disease (=0)</span><span>164 (54.3%)</span></li>
    <li><span>Columns</span><span>14</span></li>
    <li><span>Numerical</span><span>5</span></li>
    <li><span>Categorical</span><span>8</span></li>
  </ul></div>`,
  cleaning:`<div class="rpc"><div class="rl">Cleaning Summary</div><ul class="rml">
    <li><span>Raw rows</span><span>1,025</span></li>
    <li><span>Duplicates</span><span style="color:#d97706">723 removed</span></li>
    <li><span>ca=4 imputed</span><span>4 → mode=0</span></li>
    <li><span>thal=0 imputed</span><span>2 → mode=2</span></li>
    <li><span>Final rows</span><span>302</span></li>
  </ul></div>`,
  dist:`<div class="rpc"><div class="rl">Distribution</div><ul class="rml">
    <li><span>age skew</span><span style="color:#2a7ea0">-0.20</span></li>
    <li><span>chol skew</span><span style="color:#c0622a">+1.15</span></li>
    <li><span>oldpeak skew</span><span style="color:#c0622a">+1.27</span></li>
    <li><span>60-69 disease %</span><span style="color:#c0392b">60.0%</span></li>
  </ul></div>`,
  stats:`<div class="rpc"><div class="rl">Key Stats</div><ul class="rml">
    <li><span>Largest d</span><span>oldpeak 0.95</span></li>
    <li><span>chol p-value</span><span style="color:#c0392b">0.158 NS</span></li>
    <li><span>fbs p-value</span><span style="color:#c0392b">0.761 NS</span></li>
    <li><span>Bootstrap CI</span><span>[135, 143]</span></li>
  </ul></div>`,
  corr:`<div class="rpc"><div class="rl">Top Correlations</div><ul class="rml">
    <li><span>oldpeak↔dis</span><span style="color:#c0392b">+0.429</span></li>
    <li><span>thalach↔dis</span><span style="color:#2a8c52">-0.420</span></li>
    <li><span>thal V</span><span>0.527</span></li>
    <li><span>All VIF</span><span style="color:#2a8c52">&lt;2</span></li>
  </ul></div>`,
  advanced:`<div class="rpc"><div class="rl">Advanced</div><ul class="rml">
    <li><span>Strongest pair</span><span>thalach↔oldpeak</span></li>
    <li><span>Highest CV</span><span>oldpeak 112%</span></li>
    <li><span>60-69 strat</span><span>60% disease</span></li>
  </ul></div>`,
  charts:`<div class="rpc"><div class="rl">Chart Guide</div>
    <span class="pill r">&#9679; Disease</span><span class="pill b">&#9679; No Disease</span></div>`,
  model:`<div class="rpc"><div class="rl">Model</div><ul class="rml">
    <li><span>Accuracy</span><span style="color:#2a8c52">78.2%</span></li>
    <li><span>F1</span><span>0.808</span></li>
    <li><span>False negatives</span><span style="color:#c0392b">41</span></li>
  </ul></div>`,
  insights:`<div class="rpc"><div class="rl">Top 5</div><ul class="rml">
    <li><span>#1 oldpeak</span><span>d=0.95</span></li>
    <li><span>#2 thalach</span><span>d=0.93</span></li>
    <li><span>#3 thal/cp</span><span>V≈0.52</span></li>
    <li><span>#4 60-69</span><span>60%</span></li>
    <li><span>#5 chol</span><span>NS</span></li>
  </ul></div>`,
  conclusion:`<div class="rpc"><div class="rl">Summary</div><ul class="rml">
    <li><span>Disease</span><span>138 / 302</span></li>
    <li><span>Accuracy</span><span>78.2%</span></li>
    <li><span>Recs</span><span>2</span></li>
  </ul></div>`,
}};

function go(name) {{
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById('page-' + name).classList.add('active');
  event.currentTarget.classList.add('active');
  document.getElementById('rp-content').innerHTML = RP_CONTENT[name] || '';
}}
document.getElementById('rp-content').innerHTML = RP_CONTENT['data'];
</script>
</body>
</html>'''

# Write file
out_path = os.path.join(BASE, 'heart_dashboard_756137.html')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(HTML)

size_mb = os.path.getsize(out_path) / (1024*1024)
print(f'Written: {out_path}  ({size_mb:.1f} MB)')
