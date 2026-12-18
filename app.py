"""
Heart disease: reading the warning signs
Streamlit dashboard — MCA A 1st Year Project
Student: U Dhanya Chandrashekar | Register: 26250213
University: St Aloysius Deemed to be University
Date: 18-12-2026
"""

import os
import io
import pathlib

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

# ── Colour palette ──────────────────────────────────────────────────────────
C_DISEASE   = "#e74c3c"   # red   – heart disease present
C_NO_DISEASE = "#74b9d4"  # blue  – no disease
COLOR_MAP   = {1: C_DISEASE, 0: C_NO_DISEASE}
LABEL_MAP   = {1: "Disease (1)", 0: "No Disease (0)"}

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Heart Disease Dashboard",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-title  {font-size:2rem; font-weight:700; color:#c0392b; margin-bottom:0;}
    .sub-title   {font-size:1rem; color:#555; margin-top:0;}
    .kpi-label   {font-size:.8rem; color:#888; text-transform:uppercase;}
    .section-hdr {font-size:1.3rem; font-weight:600; border-left:4px solid #c0392b;
                  padding-left:.5rem; margin-top:1.2rem; margin-bottom:.4rem;}
</style>
""", unsafe_allow_html=True)

# ── Data loading ─────────────────────────────────────────────────────────────
BASE = pathlib.Path(__file__).parent
PARQUET = BASE / "data" / "clean.parquet"
CSV_RAW = BASE / "heart.csv"

@st.cache_data
def load_data() -> pd.DataFrame:
    if PARQUET.exists():
        df = pd.read_parquet(PARQUET)
        if "disease" not in df.columns and "target" in df.columns:
            df["disease"] = 1 - df["target"]
        return df

    # ── Fallback: clean heart.csv inline ────────────────────────────────────
    if not CSV_RAW.exists():
        st.error("Neither data/clean.parquet nor heart.csv found. Place heart.csv in d:\\IBM_MCA\\")
        st.stop()

    df = pd.read_csv(CSV_RAW)
    df = df.drop_duplicates()                           # remove 723 duplicates → 302 rows
    df["ca"]   = df["ca"].replace(4, df["ca"].mode()[0])    # ca=4 invalid → mode (0)
    df["thal"] = df["thal"].replace(0, df["thal"].mode()[0])# thal=0 invalid → mode (2)
    df["disease"] = 1 - df["target"]
    os.makedirs(BASE / "data", exist_ok=True)
    df.to_parquet(PARQUET, index=False)
    return df

df_full = load_data()

# ── Column metadata ───────────────────────────────────────────────────────────
COL_DESC = {
    "age":      "Age (years)",
    "sex":      "Sex (1=Male, 0=Female)",
    "cp":       "Chest Pain Type (0–3)",
    "trestbps": "Resting Blood Pressure (mm Hg)",
    "chol":     "Serum Cholesterol (mg/dl)",
    "fbs":      "Fasting Blood Sugar >120 mg/dl",
    "restecg":  "Resting ECG (0–2)",
    "thalach":  "Max Heart Rate Achieved",
    "exang":    "Exercise-Induced Angina",
    "oldpeak":  "ST Depression (Exercise vs Rest)",
    "slope":    "Slope of Peak ST Segment",
    "ca":       "Major Vessels Coloured (0–3)",
    "thal":     "Thalassemia Type",
    "target":   "Original Target (0=disease, 1=no disease)",
    "disease":  "Disease Label (1=present, 0=absent)",
}
NUMERIC_COLS = ["age", "trestbps", "chol", "thalach", "oldpeak"]
CATEG_COLS   = ["sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal"]

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ❤️ Heart Disease Dashboard")
    st.markdown("---")

    # Navigation
    page = st.radio(
        "Navigate",
        ["The Data", "Cleaning", "Distribution", "Statistics", "Correlation", "Insights", "Conclusion"],
        label_visibility="collapsed",
    )
    st.markdown("---")

    # Filters
    st.markdown("### 🔍 Filters")
    age_range = st.slider(
        "Age range",
        int(df_full["age"].min()), int(df_full["age"].max()),
        (int(df_full["age"].min()), int(df_full["age"].max())),
    )
    sex_opts  = st.multiselect("Sex", options=[0, 1], default=[0, 1],
                               format_func=lambda x: "Male" if x == 1 else "Female")
    dis_opts  = st.multiselect("Disease status", options=[0, 1], default=[0, 1],
                               format_func=lambda x: "Disease (1)" if x == 1 else "No Disease (0)")

    st.markdown("---")

    # My Profile
    st.markdown("### 👤 My Profile")
    st.markdown("""
| | |
|---|---|
| **Name** | U Dhanya Chandrashekar |
| **Reg. No.** | 26250213 |
| **Class** | MCA 'A' 1st Year |
| **University** | St Aloysius Deemed to be University |
| **Date** | 18-12-2026 |
""")
    st.markdown("**Project:** Heart disease: reading the warning signs")
    st.markdown("**Topic:** Which clinical measurements differ most between patients with and without heart disease")
    st.markdown("**Source:** [Kaggle Dataset](https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset)")

# ── Apply filters ─────────────────────────────────────────────────────────────
if not sex_opts:
    sex_opts = [0, 1]
if not dis_opts:
    dis_opts = [0, 1]

df = df_full[
    df_full["age"].between(age_range[0], age_range[1]) &
    df_full["sex"].isin(sex_opts) &
    df_full["disease"].isin(dis_opts)
].copy()

df["disease_label"] = df["disease"].map(LABEL_MAP)

n_total    = len(df_full)
n_filtered = len(df)
n_disease  = int((df["disease"] == 1).sum())
n_no_dis   = int((df["disease"] == 0).sum())
pct_dis    = round(n_disease / n_filtered * 100, 1) if n_filtered else 0

# ── Helper: KPI row ───────────────────────────────────────────────────────────
def kpi_row():
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total (filtered)", n_filtered, f"of {n_total}")
    k2.metric("Heart Disease (1)", n_disease)
    k3.metric("No Disease (0)",    n_no_dis)
    k4.metric("Disease %",  f"{pct_dis}%")
    k5.metric("Avg Age", f"{df['age'].mean():.1f}" if n_filtered else "—")

# ── Helper: download button ───────────────────────────────────────────────────
def download_button():
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    st.download_button(
        "⬇ Download filtered data (CSV)",
        data=buf.getvalue(),
        file_name="heart_filtered.csv",
        mime="text/csv",
    )

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 – THE DATA
# ═══════════════════════════════════════════════════════════════════════════════
if page == "The Data":
    st.markdown('<p class="main-title">❤️ Heart Disease: Reading the Warning Signs</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Which clinical measurements differ most between patients with and without heart disease?</p>', unsafe_allow_html=True)

    st.info("**Highlights of this section:** Overview of the cleaned dataset — 302 rows, 15 columns. "
            "disease = 1 − target (disease=1 means heart disease present). "
            "Use sidebar filters to slice the data interactively.")

    kpi_row()
    st.markdown("---")

    col_left, col_right = st.columns([3, 1])
    with col_left:
        st.markdown('<p class="section-hdr">Dataset Preview (first 7 rows)</p>', unsafe_allow_html=True)
        st.dataframe(df.head(7), height=280, use_container_width=True)
        with st.expander("🔎 Show all rows"):
            st.dataframe(df, use_container_width=True)
        download_button()

    with col_right:
        st.markdown('<p class="section-hdr">Column Guide</p>', unsafe_allow_html=True)
        guide = pd.DataFrame({"Column": COL_DESC.keys(), "Description": COL_DESC.values()})
        st.dataframe(guide, height=500, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-hdr">Disease Distribution</p>', unsafe_allow_html=True)
    fig_pie = px.pie(
        df, names="disease_label",
        color="disease_label",
        color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
        title="Heart Disease vs No Disease",
        hole=0.4,
    )
    fig_pie.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 – CLEANING
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Cleaning":
    st.markdown('<p class="main-title">🧹 Data Cleaning</p>', unsafe_allow_html=True)
    st.info("**Highlights of this section:** 723 duplicate rows were removed from 1025 → 302 unique rows. "
            "Invalid codes (ca=4, thal=0) were replaced with the mode of each column. "
            "disease = 1 − target was derived to make disease=1 mean 'present'.")

    kpi_row()
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<p class="section-hdr">Cleaning Steps</p>', unsafe_allow_html=True)
        steps = pd.DataFrame({
            "Step": [
                "1. Load raw heart.csv",
                "2. Remove duplicates",
                "3. Fix ca = 4 (invalid)",
                "4. Fix thal = 0 (invalid)",
                "5. Derive disease column",
                "6. Save clean.parquet",
            ],
            "Before": ["1025 rows", "1025 rows", "ca has code 4", "thal has code 0", "No disease col", "—"],
            "After":  ["1025 rows", "302 rows",  "ca=4 → mode (0)", "thal=0 → mode (2)", "disease = 1−target", "302×15"],
        })
        st.dataframe(steps, use_container_width=True, hide_index=True)

    with col2:
        st.markdown('<p class="section-hdr">Row Count: Before vs After Cleaning</p>', unsafe_allow_html=True)
        fig_bar = px.bar(
            x=["Raw (with duplicates)", "Clean (unique)"],
            y=[1025, 302],
            color=["Raw (with duplicates)", "Clean (unique)"],
            color_discrete_map={"Raw (with duplicates)": "#aaa", "Clean (unique)": C_DISEASE},
            labels={"x": "", "y": "Row count"},
            text=[1025, 302],
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(showlegend=False, yaxis_range=[0, 1200])
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-hdr">ca and thal Value Counts (cleaned data)</p>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        ca_counts = df_full["ca"].value_counts().reset_index()
        ca_counts.columns = ["ca", "count"]
        fig_ca = px.bar(ca_counts, x="ca", y="count", title="ca distribution (post-clean)",
                        color_discrete_sequence=[C_NO_DISEASE], text="count")
        fig_ca.update_traces(textposition="outside")
        st.plotly_chart(fig_ca, use_container_width=True)
    with c2:
        thal_counts = df_full["thal"].value_counts().reset_index()
        thal_counts.columns = ["thal", "count"]
        fig_th = px.bar(thal_counts, x="thal", y="count", title="thal distribution (post-clean)",
                        color_discrete_sequence=[C_NO_DISEASE], text="count")
        fig_th.update_traces(textposition="outside")
        st.plotly_chart(fig_th, use_container_width=True)

    download_button()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 – DISTRIBUTION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Distribution":
    st.markdown('<p class="main-title">📊 Distributions by Disease Status</p>', unsafe_allow_html=True)
    st.info("**Highlights of this section:** Compare the spread and shape of each numeric feature "
            "between disease=1 (red) and disease=0 (blue). Box plots show medians and outliers clearly.")

    kpi_row()
    st.markdown("---")

    num_col = st.selectbox("Select numeric feature", NUMERIC_COLS, index=0)

    c1, c2 = st.columns(2)
    with c1:
        fig_hist = px.histogram(
            df, x=num_col, color="disease_label",
            color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
            barmode="overlay", opacity=0.7,
            title=f"{num_col} — Histogram by Disease Status",
            labels={"disease_label": "Status"},
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with c2:
        fig_box = px.box(
            df, x="disease_label", y=num_col,
            color="disease_label",
            color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
            title=f"{num_col} — Box Plot by Disease Status",
            labels={"disease_label": "Status"},
            points="outliers",
        )
        st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-hdr">Categorical Feature Distribution</p>', unsafe_allow_html=True)
    cat_col = st.selectbox("Select categorical feature", CATEG_COLS, index=1)

    cat_counts = (
        df.groupby([cat_col, "disease_label"])
        .size().reset_index(name="count")
    )
    fig_grp = px.bar(
        cat_counts, x=cat_col, y="count", color="disease_label",
        color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
        barmode="group",
        title=f"{cat_col} — Count by Disease Status",
        labels={"disease_label": "Status"},
        text="count",
    )
    fig_grp.update_traces(textposition="outside")
    st.plotly_chart(fig_grp, use_container_width=True)

    download_button()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 – STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Statistics":
    st.markdown('<p class="main-title">📐 Descriptive Statistics</p>', unsafe_allow_html=True)
    st.info("**Highlights of this section:** Group-wise summary statistics and independent-samples t-tests "
            "show which features differ significantly (p < 0.05) between disease=1 and disease=0 patients.")

    kpi_row()
    st.markdown("---")

    col_sel = st.selectbox("Select numeric column for group comparison", NUMERIC_COLS)

    g1 = df[df["disease"] == 1][col_sel].dropna()
    g0 = df[df["disease"] == 0][col_sel].dropna()

    if len(g1) > 1 and len(g0) > 1:
        t_stat, p_val = stats.ttest_ind(g1, g0)
        sig = "✅ Significant (p < 0.05)" if p_val < 0.05 else "❌ Not significant"

        s1, s2, s3 = st.columns(3)
        s1.metric(f"Mean — Disease (1)", f"{g1.mean():.2f}")
        s2.metric(f"Mean — No Disease (0)", f"{g0.mean():.2f}")
        s3.metric("T-test p-value", f"{p_val:.4f}", sig)
    else:
        st.warning("Not enough data in one group for t-test. Adjust filters.")

    st.markdown("---")
    st.markdown('<p class="section-hdr">Summary Statistics by Disease Status</p>', unsafe_allow_html=True)
    desc = df.groupby("disease")[NUMERIC_COLS].describe().round(2)
    st.dataframe(desc, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-hdr">T-test Summary — All Numeric Features</p>', unsafe_allow_html=True)
    rows = []
    for c in NUMERIC_COLS:
        a = df_full[df_full["disease"] == 1][c].dropna()
        b = df_full[df_full["disease"] == 0][c].dropna()
        if len(a) > 1 and len(b) > 1:
            t, p = stats.ttest_ind(a, b)
            rows.append({"Feature": c, "Mean (disease=1)": round(a.mean(), 2),
                         "Mean (disease=0)": round(b.mean(), 2),
                         "t-stat": round(t, 3), "p-value": round(p, 4),
                         "Significant?": "Yes" if p < 0.05 else "No"})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    fig_violin = px.violin(
        df, x="disease_label", y=col_sel,
        color="disease_label",
        color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
        box=True, points="all",
        title=f"{col_sel} — Violin Plot by Disease Status",
        labels={"disease_label": "Status"},
    )
    st.plotly_chart(fig_violin, use_container_width=True)
    download_button()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 – CORRELATION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Correlation":
    st.markdown('<p class="main-title">🔗 Correlation Analysis</p>', unsafe_allow_html=True)
    st.info("**Highlights of this section:** Heatmap of Pearson correlations. "
            "disease correlates negatively with thalach (max HR) and positively with oldpeak (ST depression). "
            "Scatter plot shows feature relationships coloured by disease status.")

    kpi_row()
    st.markdown("---")

    num_df = df_full[NUMERIC_COLS + ["disease"]].copy()
    corr   = num_df.corr().round(2)

    fig_heat = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale="RdBu",
        zmid=0,
        text=corr.values,
        texttemplate="%{text}",
        textfont={"size": 11},
        colorbar={"title": "r"},
    ))
    fig_heat.update_layout(title="Pearson Correlation Heatmap", height=420)
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-hdr">Scatter Plot (colour = disease status)</p>', unsafe_allow_html=True)
    sc1, sc2 = st.columns(2)
    with sc1:
        x_feat = st.selectbox("X-axis", NUMERIC_COLS, index=0)
    with sc2:
        y_feat = st.selectbox("Y-axis", NUMERIC_COLS, index=3)

    fig_sc = px.scatter(
        df, x=x_feat, y=y_feat,
        color="disease_label",
        color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
        opacity=0.65, size_max=8,
        title=f"{x_feat} vs {y_feat}",
        labels={"disease_label": "Status"},
        hover_data=["age", "sex"],
        trendline="ols",
    )
    st.plotly_chart(fig_sc, use_container_width=True)
    download_button()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 6 – INSIGHTS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Insights":
    st.markdown('<p class="main-title">💡 Key Clinical Insights</p>', unsafe_allow_html=True)
    st.info("**Highlights of this section:** Top 5 ranked findings derived from statistical comparisons "
            "and domain knowledge. disease=1 means heart disease is **present**; disease=0 means absent.")

    kpi_row()
    st.markdown("---")

    # Pre-compute stats on full cleaned dataset
    thalach_d1 = df_full[df_full["disease"] == 1]["thalach"].mean()
    thalach_d0 = df_full[df_full["disease"] == 0]["thalach"].mean()
    oldpeak_d1 = df_full[df_full["disease"] == 1]["oldpeak"].mean()
    oldpeak_d0 = df_full[df_full["disease"] == 0]["oldpeak"].mean()
    chol_d1    = df_full[df_full["disease"] == 1]["chol"].mean()
    chol_d0    = df_full[df_full["disease"] == 0]["chol"].mean()
    age_d1     = df_full[df_full["disease"] == 1]["age"].mean()
    age_d0     = df_full[df_full["disease"] == 0]["age"].mean()

    cp_dis = df_full[df_full["disease"] == 1]["cp"].value_counts(normalize=True).get(0, 0) * 100
    ca_dis = df_full[df_full["disease"] == 1]["ca"].mean()
    ca_nod = df_full[df_full["disease"] == 0]["ca"].mean()

    insights = [
        {
            "rank": "🥇 Insight 1",
            "title": "Max Heart Rate (thalach) is the strongest discriminator",
            "body": (
                f"Patients **with** heart disease (disease=1) achieve a significantly **lower** peak heart rate "
                f"({thalach_d1:.1f} bpm) compared to those without disease ({thalach_d0:.1f} bpm). "
                "A reduced cardiac reserve under stress is a hallmark of coronary artery disease."
            ),
            "feature": "thalach",
        },
        {
            "rank": "🥈 Insight 2",
            "title": "ST Depression (oldpeak) rises sharply with disease",
            "body": (
                f"Mean oldpeak is **{oldpeak_d1:.2f}** for disease=1 vs **{oldpeak_d0:.2f}** for disease=0. "
                "ST-segment depression during exercise reflects myocardial ischaemia and is one of the "
                "most reliable non-invasive markers of coronary artery blockage."
            ),
            "feature": "oldpeak",
        },
        {
            "rank": "🥉 Insight 3",
            "title": "Chest pain type (cp=0, asymptomatic) is counter-intuitively linked to disease",
            "body": (
                f"About {cp_dis:.1f}% of disease=1 patients show asymptomatic chest pain (cp=0). "
                "Silent ischaemia is a known danger — patients feel no warning pain yet still have "
                "significant coronary artery disease, making routine screening critical."
            ),
            "feature": "cp",
        },
        {
            "rank": "4️⃣ Insight 4",
            "title": "Number of major vessels (ca) predicts disease severity",
            "body": (
                f"Average ca = **{ca_dis:.2f}** in disease=1 patients vs **{ca_nod:.2f}** in disease=0. "
                "More vessels coloured by fluoroscopy indicates more extensive coronary involvement and "
                "strongly correlates with disease presence."
            ),
            "feature": "ca",
        },
        {
            "rank": "5️⃣ Insight 5",
            "title": "Age and cholesterol show moderate differences",
            "body": (
                f"Disease=1 patients are slightly **older** on average ({age_d1:.1f} vs {age_d0:.1f} yrs). "
                f"Cholesterol is marginally higher for disease=1 ({chol_d1:.1f} vs {chol_d0:.1f} mg/dl), "
                "but high statistical overlap means cholesterol alone is a weak predictor in this dataset."
            ),
            "feature": "chol",
        },
    ]

    for ins in insights:
        with st.expander(f"{ins['rank']} — {ins['title']}", expanded=True):
            st.markdown(ins["body"])
            feat = ins["feature"]
            if feat in NUMERIC_COLS:
                fig_i = px.box(
                    df_full, x=df_full["disease"].map(LABEL_MAP), y=feat,
                    color=df_full["disease"].map(LABEL_MAP),
                    color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
                    points="outliers",
                    labels={"x": "Disease Status", "color": "Status"},
                )
                fig_i.update_layout(height=300, margin={"t": 20, "b": 20}, showlegend=False)
                st.plotly_chart(fig_i, use_container_width=True)
            else:
                # categorical bar
                cnt = (df_full.groupby([feat, df_full["disease"].map(LABEL_MAP)])
                       .size().reset_index(name="count"))
                cnt.columns = [feat, "Status", "count"]
                fig_i = px.bar(
                    cnt, x=feat, y="count", color="Status",
                    color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
                    barmode="group", labels={"count": "Count"},
                )
                fig_i.update_layout(height=300, margin={"t": 20, "b": 20})
                st.plotly_chart(fig_i, use_container_width=True)

    download_button()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 7 – CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Conclusion":
    st.markdown('<p class="main-title">🏁 Conclusion</p>', unsafe_allow_html=True)
    st.info("**Highlights of this section:** Summary of findings, recommended next steps, "
            "and a final reflection on which clinical features matter most for early detection.")

    kpi_row()
    st.markdown("---")

    st.markdown("""
### Summary of Findings

This project analysed **302 unique patient records** from the UCI Heart Disease dataset after removing 723 duplicates and correcting invalid codes.

| Feature | Disease=1 | Disease=0 | Significance |
|---|---|---|---|
| Max Heart Rate (thalach) | ↓ Lower | ↑ Higher | ✅ p < 0.05 |
| ST Depression (oldpeak) | ↑ Higher | ↓ Lower | ✅ p < 0.05 |
| Major vessels (ca) | ↑ More | ↓ Fewer | ✅ p < 0.05 |
| Asymptomatic CP (cp=0) | More common | Less common | ✅ Marked |
| Cholesterol (chol) | Slightly ↑ | Slightly ↓ | Weak |

### Key Takeaway

> **A lower maximum heart rate, greater ST depression, and more fluoroscopy-coloured vessels are the three strongest clinical indicators of heart disease in this dataset.**

### Note on the Label

`disease = 1 − target`  
In the original CSV, `target = 1` means *no disease* and `target = 0` means *disease present* — which is counter-intuitive.  
We re-coded so that **disease = 1 always means heart disease is present** throughout this dashboard.

### Recommendations

1. Screen patients with **low exercise heart rates** proactively.
2. Include **exercise ECG (oldpeak)** as a routine screening metric.
3. Do not rely on chest pain alone — **asymptomatic patients** can still have significant disease.
4. Consider building a **logistic regression or random-forest classifier** using thalach, oldpeak, ca, cp as top features.
5. Validate findings on a larger, more geographically diverse dataset.
""")

    st.markdown("---")
    st.markdown('<p class="section-hdr">Final Distribution Snapshot</p>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        fig_age = px.histogram(
            df_full, x="age", color=df_full["disease"].map(LABEL_MAP),
            color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
            barmode="overlay", opacity=0.7, title="Age Distribution by Disease Status",
            labels={"color": "Status"},
        )
        st.plotly_chart(fig_age, use_container_width=True)

    with c2:
        fig_thal = px.histogram(
            df_full, x="thalach", color=df_full["disease"].map(LABEL_MAP),
            color_discrete_map={LABEL_MAP[1]: C_DISEASE, LABEL_MAP[0]: C_NO_DISEASE},
            barmode="overlay", opacity=0.7, title="Max Heart Rate by Disease Status",
            labels={"color": "Status"},
        )
        st.plotly_chart(fig_thal, use_container_width=True)

    st.markdown("---")
    st.markdown("""
---
*Project: Heart disease: reading the warning signs — MCA 'A' 1st Year, St Aloysius Deemed to be University*  
*Student: U Dhanya Chandrashekar | Reg. 26250213 | 18-12-2026*  
*Data: [Kaggle — Heart Disease Dataset](https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset)*
""")
    download_button()
