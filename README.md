# Heart Disease: Reading the Warning Signs

**A data analysis project exploring which clinical measurements differ most between patients with and without heart disease.**

---

## Author

| Field | Detail |
|---|---|
| Name | U Dhanya Chandrashekar |
| Programme | MCA · 1st Year · Section A |
| Institution | St Aloysius Deemed to be University |
| Date | 18 December 2026 |

---

## Dataset

- **Source:** Kaggle — [Heart Disease Dataset](https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset)
- **Raw rows:** 1,025 &nbsp;→&nbsp; **Clean rows:** 302 (723 duplicates removed)
- **Features:** 14 (5 numerical, 8 categorical, 1 target)
- **Target:** `disease = 1` (heart disease present) in **138 patients (45.7%)**

---

## Key Findings

1. **ST depression (oldpeak)** is the strongest numerical predictor — Cohen's d ≈ 0.95.
2. **Max heart rate (thalach)** is the second strongest — Cohen's d ≈ 0.93; higher heart rate correlates with *no* disease.
3. **Thalassemia type (thal)** and **chest pain type (cp)** are the strongest categorical predictors — Cramér's V ≈ 0.53 each.
4. **Cholesterol and fasting blood sugar are NOT significant** in this dataset (p = 0.158 and p = 0.761 respectively).
5. The **60–69 age band** shows a 60% disease rate — the highest of any age group.
6. A simple 4-feature logistic regression achieves **78.2% accuracy** (F1 = 0.808), with 41 false negatives.

---

## Project Structure

```
IBM_MCA/
├── heart_dashboard_756137.html   # Self-contained interactive dashboard (open in browser)
└── README.md                     # This file
```

---

## How to Run

No build step or server required — the dashboard is a **single self-contained HTML file**.

1. Download or clone this repository.
2. Open `heart_dashboard_756137.html` in any modern browser (Chrome, Edge, Firefox).
3. Navigate between sections using the left sidebar.

### AI Assistant (optional)

The dashboard includes a built-in AI Assistant tab powered by **Groq (llama3-8b-8192)**:

1. Get a free API key at [console.groq.com](https://console.groq.com).
2. Click **AI Assistant** in the sidebar.
3. Paste your key into the field and click **Set Key**.
4. Ask any question about the dataset, cleaning, statistics, or model results.

> Your key is held in browser memory only and is never saved to disk or sent anywhere except directly to Groq.

---

## Limitations

- 70.5% of the raw file were exact duplicates — source quality should be verified before clinical use.
- Only 302 unique rows; results may not generalise to broader populations.
- The logistic model was evaluated on training data (no train/test split) — accuracy figures are optimistic.
- All findings are **associative only** — no causal mechanism is established.

---

> ⚠️ **Not medical advice.** This project is an academic data analysis exercise only.
