import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from scipy import stats
from scipy.stats import chi2_contingency, ttest_ind, pearsonr, spearmanr
import json, os, warnings, base64, io
warnings.filterwarnings('ignore')

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heart_output')
os.makedirs(OUT, exist_ok=True)

# ── Colour palette ────────────────────────────────────────────────────────────
C = {
    'disease': '#e05252',   # target=0 → disease
    'healthy': '#74b9d4',   # target=1 → no disease
    'purple':  '#c084b8',
    'grid':    '#e5e7eb',
    'dark':    '#6b4f7e',
}

def savefig(name):
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, name), dpi=130, bbox_inches='tight')
    plt.close()

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

# ══════════════════════════════════════════════════════════════════════════════
# 1. LOAD & CLEAN
# ══════════════════════════════════════════════════════════════════════════════
raw = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heart.csv'))
orig_rows = len(raw)

# Remove duplicates
df = raw.drop_duplicates().reset_index(drop=True)
dup_removed = orig_rows - len(df)
after_dup = len(df)

# CORRECT: target=0 → Disease, target=1 → No Disease
# ca=4 and thal=0 are invalid codes → treat as missing, fill with mode
invalid_ca   = int((df['ca']   == 4).sum())
invalid_thal = int((df['thal'] == 0).sum())
df.loc[df['ca']   == 4, 'ca']   = np.nan
df.loc[df['thal'] == 0, 'thal'] = np.nan

mode_ca   = int(df['ca'].mode()[0])
mode_thal = int(df['thal'].mode()[0])
df['ca'].fillna(mode_ca,   inplace=True)
df['thal'].fillna(mode_thal, inplace=True)
df['ca']   = df['ca'].astype(int)
df['thal'] = df['thal'].astype(int)

missing_before = int(raw.isnull().sum().sum())
final_rows = len(df)

# Groups: disease=0, healthy=1
dis = df[df['target'] == 0]
hlt = df[df['target'] == 1]
n_dis = len(dis)
n_hlt = len(hlt)

# ── Age bands ─────────────────────────────────────────────────────────────────
bins   = [0, 40, 50, 60, 70, 100]
labels = ['<40', '40-49', '50-59', '60-69', '70+']
df['age_band'] = pd.cut(df['age'], bins=bins, labels=labels, right=False)

# ══════════════════════════════════════════════════════════════════════════════
# 2. DESCRIPTIVE STATS
# ══════════════════════════════════════════════════════════════════════════════
NUM_COLS = ['age','trestbps','chol','thalach','oldpeak']
CAT_COLS = ['sex','cp','fbs','restecg','exang','slope','ca','thal']

desc_full = df[NUM_COLS].describe()
stats_records = []
for col in NUM_COLS:
    # 95% CI for mean
    n  = len(df[col])
    m  = df[col].mean()
    se = df[col].std() / np.sqrt(n)
    ci_lo, ci_hi = m - 1.96*se, m + 1.96*se

    # Group means
    m_dis = dis[col].mean()
    m_hlt = hlt[col].mean()

    # t-test
    t_stat, p_val = ttest_ind(dis[col], hlt[col])
    # Cohen's d
    pooled_std = np.sqrt(((n_dis-1)*dis[col].std()**2 + (n_hlt-1)*hlt[col].std()**2) / (n_dis+n_hlt-2))
    cohens_d = (m_dis - m_hlt) / pooled_std if pooled_std > 0 else 0

    stats_records.append({
        'column':  col,
        'n':       int(n),
        'mean':    round(m, 2),
        'std':     round(df[col].std(), 2),
        'min':     round(df[col].min(), 2),
        'q25':     round(df[col].quantile(.25), 2),
        'median':  round(df[col].median(), 2),
        'q75':     round(df[col].quantile(.75), 2),
        'max':     round(df[col].max(), 2),
        'skew':    round(df[col].skew(), 3),
        'ci_lo':   round(ci_lo, 2),
        'ci_hi':   round(ci_hi, 2),
        'mean_dis': round(m_dis, 2),
        'mean_hlt': round(m_hlt, 2),
        't_stat':  round(t_stat, 3),
        'p_val':   round(p_val, 4),
        'cohens_d': round(cohens_d, 3),
    })

# ══════════════════════════════════════════════════════════════════════════════
# 3. CHI-SQUARE for cp  |  one non-significant result: fbs
# ══════════════════════════════════════════════════════════════════════════════
def cramers_v(col1, col2):
    ct  = pd.crosstab(col1, col2)
    chi2, p, dof, _ = chi2_contingency(ct)
    n   = ct.sum().sum()
    r, k = ct.shape
    v = np.sqrt(chi2 / (n * (min(r,k) - 1)))
    return round(v, 3), round(p, 4)

chi_cp_v,  chi_cp_p  = cramers_v(df['cp'],  df['target'])
chi_fbs_v, chi_fbs_p = cramers_v(df['fbs'], df['target'])   # non-significant

# ══════════════════════════════════════════════════════════════════════════════
# 4. CORRELATION
# ══════════════════════════════════════════════════════════════════════════════
corr_pearson  = df[NUM_COLS+['target']].corr(method='pearson').round(3)
corr_spearman = df[NUM_COLS+['target']].corr(method='spearman').round(3)

# Top 10 correlated pairs (absolute, excluding diagonal & duplicates)
pairs = []
cols_all = NUM_COLS + ['target']
for i in range(len(cols_all)):
    for j in range(i+1, len(cols_all)):
        r, p = pearsonr(df[cols_all[i]], df[cols_all[j]])
        pairs.append({'a': cols_all[i], 'b': cols_all[j], 'r': round(r,3), 'p': round(p,4)})
pairs_sorted = sorted(pairs, key=lambda x: abs(x['r']), reverse=True)[:10]

# Cramer's V for all categorical pairs vs target
cramers = {}
for col in CAT_COLS:
    v, p = cramers_v(df[col], df['target'])
    cramers[col] = {'v': v, 'p': p}

# ══════════════════════════════════════════════════════════════════════════════
# 5. SAMPLING & BOOTSTRAP
# ══════════════════════════════════════════════════════════════════════════════
np.random.seed(42)
# Bootstrap 95% CI for mean thalach in disease group
boot_means = [dis['thalach'].sample(len(dis), replace=True).mean() for _ in range(2000)]
boot_ci = (round(np.percentile(boot_means, 2.5), 2), round(np.percentile(boot_means, 97.5), 2))

# Permutation test: thalach difference
obs_diff = dis['thalach'].mean() - hlt['thalach'].mean()
perm_diffs = []
combined = df['thalach'].values.copy()
for _ in range(5000):
    np.random.shuffle(combined)
    perm_diffs.append(combined[:n_dis].mean() - combined[n_dis:].mean())
perm_p = round(np.mean(np.abs(perm_diffs) >= abs(obs_diff)), 4)

# ══════════════════════════════════════════════════════════════════════════════
# 6. LOGISTIC REGRESSION (manual, numpy only)
# ══════════════════════════════════════════════════════════════════════════════
from numpy.linalg import lstsq

def sigmoid(z): return 1 / (1 + np.exp(-np.clip(z, -500, 500)))

def logistic_fit(X, y, lr=0.1, iters=1000):
    X = np.column_stack([np.ones(len(X)), X])
    theta = np.zeros(X.shape[1])
    for _ in range(iters):
        h = sigmoid(X @ theta)
        theta -= lr / len(y) * X.T @ (h - y)
    return theta

# Features: thalach, oldpeak, age, cp (standardised)
feat_cols = ['thalach', 'oldpeak', 'age', 'cp']
X_raw = df[feat_cols].values.astype(float)
X_std = (X_raw - X_raw.mean(0)) / (X_raw.std(0) + 1e-9)
y     = df['target'].values.astype(float)   # 1=healthy, 0=disease

theta = logistic_fit(X_std, y, lr=0.5, iters=2000)
X_aug = np.column_stack([np.ones(len(X_std)), X_std])
y_pred_prob = sigmoid(X_aug @ theta)
y_pred = (y_pred_prob >= 0.5).astype(int)

# Confusion matrix  (actual rows, predicted cols)
# rows: Actual Disease(0) / Actual Healthy(1)
# cols: Pred Disease(0)   / Pred Healthy(1)
cm = np.zeros((2,2), dtype=int)
for a, p in zip(y.astype(int), y_pred):
    cm[a][p] += 1

TP = int(cm[1][1])  # predicted healthy, actually healthy
TN = int(cm[0][0])  # predicted disease, actually disease
FP = int(cm[0][1])  # predicted healthy, actually disease
FN = int(cm[1][0])  # predicted disease, actually healthy
acc  = round((TP+TN) / len(y), 4)
prec = round(TP / (TP+FP) if (TP+FP) > 0 else 0, 4)
rec  = round(TP / (TP+FN) if (TP+FN) > 0 else 0, 4)
f1   = round(2*prec*rec / (prec+rec) if (prec+rec) > 0 else 0, 4)

lr_results = {
    'features': feat_cols,
    'coefs': {feat_cols[i]: round(float(theta[i+1]), 4) for i in range(len(feat_cols))},
    'intercept': round(float(theta[0]), 4),
    'accuracy': acc,
    'precision': prec,
    'recall': rec,
    'f1': f1,
    'cm': cm.tolist(),
}

# ══════════════════════════════════════════════════════════════════════════════
# 7. AGE BAND RISK TABLE
# ══════════════════════════════════════════════════════════════════════════════
age_risk = []
for band in labels:
    sub = df[df['age_band'] == band]
    if len(sub) == 0: continue
    n_d = int((sub['target'] == 0).sum())
    age_risk.append({
        'band': band,
        'n':    int(len(sub)),
        'n_dis': n_d,
        'pct':  round(n_d / len(sub) * 100, 1),
    })

# ══════════════════════════════════════════════════════════════════════════════
# 8. CHARTS
# ══════════════════════════════════════════════════════════════════════════════
charts = {}   # store base64

def mk_fig(w=8, h=4.5): return plt.subplots(figsize=(w, h))

LEGEND = [mpatches.Patch(color=C['disease'], label='Disease (target=0)'),
          mpatches.Patch(color=C['healthy'], label='No Disease (target=1)')]

# C1 Age distribution
fig, ax = mk_fig()
ax.hist(dis['age'], bins=15, alpha=.75, color=C['disease'], edgecolor='white', label='Disease (0)')
ax.hist(hlt['age'], bins=15, alpha=.75, color=C['healthy'], edgecolor='white', label='No Disease (1)')
ax.set(xlabel='Age (years)', ylabel='Count', title='Age Distribution by Heart Disease Status')
ax.legend(); ax.grid(axis='y', color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['age_dist'] = fig_to_b64(fig); plt.close()

# C2 Chest pain vs target
cp_labels_map = {0:'Typical\nAngina', 1:'Atypical\nAngina', 2:'Non-\nAnginal', 3:'Asympto-\nmatic'}
cp_grp = df.groupby(['cp','target']).size().unstack(fill_value=0)
fig, ax = mk_fig()
x = np.arange(len(cp_grp)); w = .35
ax.bar(x-w/2, cp_grp.get(0, [0]*len(cp_grp)), w, color=C['disease'], label='Disease (0)')
ax.bar(x+w/2, cp_grp.get(1, [0]*len(cp_grp)), w, color=C['healthy'], label='No Disease (1)')
ax.set_xticks(x)
ax.set_xticklabels([cp_labels_map.get(i, str(i)) for i in cp_grp.index], fontsize=9)
ax.set(ylabel='Count', title='Chest Pain Type vs Heart Disease Status')
ax.legend(); ax.grid(axis='y', color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['cp_target'] = fig_to_b64(fig); plt.close()

# C3 Cholesterol box plot
fig, ax = mk_fig(7, 4.5)
bp = ax.boxplot([dis['chol'].values, hlt['chol'].values], patch_artist=True, widths=.4,
                medianprops=dict(color='white', lw=2),
                flierprops=dict(marker='o', markersize=4, alpha=.5, markerfacecolor=C['purple']))
bp['boxes'][0].set_facecolor(C['disease']); bp['boxes'][1].set_facecolor(C['healthy'])
ax.set_xticklabels(['Disease (0)', 'No Disease (1)'])
ax.set(ylabel='Cholesterol (mg/dl)', title='Cholesterol Distribution by Heart Disease')
ax.grid(axis='y', color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['chol_box'] = fig_to_b64(fig); plt.close()

# C4 Scatter age vs thalach
fig, ax = mk_fig()
ax.scatter(dis['age'], dis['thalach'], alpha=.5, color=C['disease'], s=22, label='Disease (0)')
ax.scatter(hlt['age'], hlt['thalach'], alpha=.5, color=C['healthy'], s=22, label='No Disease (1)')
ax.set(xlabel='Age', ylabel='Max Heart Rate', title='Age vs Max Heart Rate')
ax.legend(); ax.grid(color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['scatter'] = fig_to_b64(fig); plt.close()

# C5 Correlation heatmap
cols_c = NUM_COLS + ['target']
mat = corr_pearson.values
fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(mat, cmap='RdYlBu', vmin=-1, vmax=1)
ax.set_xticks(range(len(cols_c))); ax.set_yticks(range(len(cols_c)))
short = ['Age','RestBP','Chol','MaxHR','OldPeak','Target']
ax.set_xticklabels(short, rotation=35, ha='right', fontsize=9)
ax.set_yticklabels(short, fontsize=9)
for i in range(len(cols_c)):
    for j in range(len(cols_c)):
        ax.text(j, i, f'{mat[i,j]:.2f}', ha='center', va='center', fontsize=8,
                color='black' if abs(mat[i,j]) < .6 else 'white')
plt.colorbar(im, ax=ax, fraction=.046, pad=.04)
ax.set_title('Pearson Correlation Heatmap', fontsize=12, fontweight='bold')
plt.tight_layout(); charts['corr'] = fig_to_b64(fig); plt.close()

# C6 Distribution dashboard: histogram + box per numerical col
fig, axes = plt.subplots(len(NUM_COLS), 2, figsize=(12, 4*len(NUM_COLS)))
col_labels = {'age':'Age (years)','trestbps':'Resting BP (mmHg)',
              'chol':'Cholesterol (mg/dl)','thalach':'Max Heart Rate','oldpeak':'ST Depression'}
for i, col in enumerate(NUM_COLS):
    ax_h = axes[i][0]
    ax_h.hist(dis[col], bins=16, alpha=.7, color=C['disease'], label='Disease (0)', edgecolor='white')
    ax_h.hist(hlt[col], bins=16, alpha=.7, color=C['healthy'], label='No Disease (1)', edgecolor='white')
    ax_h.axvline(df[col].mean(),   color=C['dark'],    ls='--', lw=1.4, label=f'Mean={df[col].mean():.1f}')
    ax_h.axvline(df[col].median(), color=C['disease'], ls=':',  lw=1.4, label=f'Med={df[col].median():.1f}')
    ax_h.set_title(f'{col_labels[col]} — Histogram', fontsize=10, fontweight='bold')
    ax_h.set_ylabel('Count', fontsize=9); ax_h.legend(fontsize=7)
    ax_h.grid(axis='y', color=C['grid'], lw=.6); ax_h.spines[['top','right']].set_visible(False)
    ax_b = axes[i][1]
    bp = ax_b.boxplot([dis[col].values, hlt[col].values], patch_artist=True, widths=.5,
                      medianprops=dict(color='white', lw=2),
                      flierprops=dict(marker='o', markersize=3, alpha=.4, markerfacecolor=C['purple']))
    bp['boxes'][0].set_facecolor(C['disease']); bp['boxes'][1].set_facecolor(C['healthy'])
    ax_b.set_xticklabels(['Disease (0)', 'No Disease (1)'], fontsize=8)
    ax_b.set_title(f'{col_labels[col]} — Box Plot', fontsize=10, fontweight='bold')
    ax_b.set_ylabel(col_labels[col], fontsize=8)
    ax_b.grid(axis='y', color=C['grid'], lw=.6); ax_b.spines[['top','right']].set_visible(False)
plt.suptitle('Data Distribution — All Numerical Columns', fontsize=13, fontweight='bold', y=1.001, color=C['dark'])
plt.tight_layout(); charts['distribution'] = fig_to_b64(fig); plt.close()

# C7 Categorical distributions
n_cat = len(CAT_COLS)
cat_labels_map = {
    'sex':    {0:'Female', 1:'Male'},
    'cp':     {0:'Typical Ang', 1:'Atypical', 2:'Non-Anginal', 3:'Asymp'},
    'fbs':    {0:'Normal', 1:'High'},
    'restecg':{0:'Normal', 1:'ST-T Abn', 2:'LV Hyp'},
    'exang':  {0:'No', 1:'Yes'},
    'slope':  {0:'Down', 1:'Flat', 2:'Up'},
    'ca':     {0:'0 vessels', 1:'1 vessel', 2:'2 vessels', 3:'3 vessels'},
    'thal':   {1:'Normal', 2:'Fixed Def', 3:'Rev Def'},
}
fig, axes2 = plt.subplots(int(np.ceil(n_cat/2)), 2, figsize=(13, 4*int(np.ceil(n_cat/2))))
axes2 = axes2.flatten()
for i, col in enumerate(CAT_COLS):
    ax = axes2[i]
    grp = df.groupby([col, 'target']).size().unstack(fill_value=0)
    x = np.arange(len(grp)); ww = .35
    ax.bar(x-ww/2, grp.get(0, [0]*len(grp)), ww, label='Disease (0)',    color=C['disease'])
    ax.bar(x+ww/2, grp.get(1, [0]*len(grp)), ww, label='No Disease (1)', color=C['healthy'])
    tick_lab = [cat_labels_map[col].get(k, str(k)) for k in grp.index]
    ax.set_xticks(x); ax.set_xticklabels(tick_lab, rotation=15, ha='right', fontsize=8)
    ax.set_title(f'{col}', fontsize=11, fontweight='bold')
    ax.set_ylabel('Count', fontsize=9); ax.legend(fontsize=8)
    ax.grid(axis='y', color=C['grid'], lw=.6); ax.spines[['top','right']].set_visible(False)
for j in range(i+1, len(axes2)): axes2[j].set_visible(False)
plt.suptitle('Categorical Column Distributions by Heart Disease Status', fontsize=13, fontweight='bold', y=1.001, color=C['dark'])
plt.tight_layout(); charts['cat_dist'] = fig_to_b64(fig); plt.close()

# C8 Age band risk
fig, ax = mk_fig(8, 4.5)
bands = [r['band'] for r in age_risk]
pcts  = [r['pct']  for r in age_risk]
bars = ax.bar(bands, pcts, color=[C['disease'] if p > 50 else C['healthy'] for p in pcts], edgecolor='white')
ax.axhline(50, color='#888', ls='--', lw=1)
for bar, pct in zip(bars, pcts):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5, f'{pct}%', ha='center', fontsize=10, fontweight='bold')
ax.set(xlabel='Age Band', ylabel='Disease Rate (%)', title='Heart Disease Rate by Age Band (target=0=Disease)', ylim=(0, 100))
ax.grid(axis='y', color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['age_bands'] = fig_to_b64(fig); plt.close()

# C9 Confusion matrix
fig, ax = plt.subplots(figsize=(5, 4))
im = ax.imshow(cm, cmap='Purples')
ax.set_xticks([0,1]); ax.set_yticks([0,1])
ax.set_xticklabels(['Pred: Disease (0)', 'Pred: Healthy (1)'])
ax.set_yticklabels(['Act: Disease (0)', 'Act: Healthy (1)'])
for i in range(2):
    for j in range(2):
        ax.text(j, i, str(cm[i][j]), ha='center', va='center', fontsize=18, fontweight='bold',
                color='white' if cm[i][j] > cm.max()*.5 else 'black')
ax.set_title(f'Confusion Matrix  (Accuracy={acc:.1%})', fontsize=11, fontweight='bold')
plt.tight_layout(); charts['confusion'] = fig_to_b64(fig); plt.close()

# C10 Logistic regression coefficient bar
feat_names = {'thalach':'Max Heart Rate','oldpeak':'ST Depression','age':'Age','cp':'Chest Pain Type'}
fig, ax = mk_fig(7, 3.5)
feat_coefs = [(feat_names[f], lr_results['coefs'][f]) for f in feat_cols]
feat_coefs.sort(key=lambda x: x[1])
names_f, coefs_f = zip(*feat_coefs)
colors_f = [C['healthy'] if c > 0 else C['disease'] for c in coefs_f]
ax.barh(names_f, coefs_f, color=colors_f, edgecolor='white')
ax.axvline(0, color='#888', lw=1)
ax.set(xlabel='Coefficient (standardised)', title='Logistic Regression — Feature Coefficients\n(positive = associated with No Disease / target=1)')
ax.grid(axis='x', color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['lr_coefs'] = fig_to_b64(fig); plt.close()

# C11 Top correlation pairs bar
fig, ax = mk_fig(8, 4)
pair_labels = [f"{p['a']} ↔ {p['b']}" for p in pairs_sorted]
pair_vals   = [p['r'] for p in pairs_sorted]
pair_colors = [C['healthy'] if r > 0 else C['disease'] for r in pair_vals]
ax.barh(pair_labels[::-1], pair_vals[::-1], color=pair_colors[::-1], edgecolor='white')
ax.axvline(0, color='#888', lw=1)
ax.set(xlabel='Pearson r', title='Top 10 Correlated Variable Pairs')
ax.grid(axis='x', color=C['grid'], lw=.8); ax.spines[['top','right']].set_visible(False)
charts['top_pairs'] = fig_to_b64(fig); plt.close()

# ══════════════════════════════════════════════════════════════════════════════
# 9. EXPORT ALL DATA
# ══════════════════════════════════════════════════════════════════════════════
# Embed all 302 rows as list
rows_data = df[['age','sex','cp','trestbps','chol','fbs','restecg','thalach','exang','oldpeak','slope','ca','thal','target']].to_dict(orient='records')

result = {
    'cleaning': {
        'orig_rows': orig_rows,
        'dup_removed': dup_removed,
        'after_dup': after_dup,
        'invalid_ca': invalid_ca,
        'invalid_thal': invalid_thal,
        'mode_ca': mode_ca,
        'mode_thal': mode_thal,
        'missing_before': missing_before,
        'final_rows': final_rows,
    },
    'stats': stats_records,
    'groups': {
        'n_dis': n_dis,
        'n_hlt': n_hlt,
        'pct_dis': round(n_dis/final_rows*100, 1),
        'pct_hlt': round(n_hlt/final_rows*100, 1),
        'avg_age_dis':  round(dis['age'].mean(), 1),
        'avg_age_hlt':  round(hlt['age'].mean(), 1),
        'avg_chol_dis': round(dis['chol'].mean(), 1),
        'avg_chol_hlt': round(hlt['chol'].mean(), 1),
        'avg_hr_dis':   round(dis['thalach'].mean(), 1),
        'avg_hr_hlt':   round(hlt['thalach'].mean(), 1),
    },
    'chi': {
        'cp_v': chi_cp_v, 'cp_p': chi_cp_p,
        'fbs_v': chi_fbs_v, 'fbs_p': chi_fbs_p,
    },
    'bootstrap': {
        'ci_lo': boot_ci[0], 'ci_hi': boot_ci[1],
        'obs_mean': round(dis['thalach'].mean(), 2),
    },
    'permutation': {
        'obs_diff': round(obs_diff, 2),
        'p': perm_p,
    },
    'lr': lr_results,
    'correlation': {
        'pearson_target': {col: round(float(corr_pearson.loc[col,'target']),3) for col in NUM_COLS},
        'spearman_target': {col: round(float(corr_spearman.loc[col,'target']),3) for col in NUM_COLS},
        'top_pairs': pairs_sorted,
        'cramers': cramers,
    },
    'age_risk': age_risk,
    'rows': rows_data,
    'charts': charts,
}

class _NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)): return int(obj)
        if isinstance(obj, (np.floating,)): return float(obj)
        if isinstance(obj, np.ndarray): return obj.tolist()
        return super().default(obj)

with open(os.path.join(OUT, 'analysis_data.json'), 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, cls=_NpEncoder)

print('DONE. final_rows=%d  n_dis=%d  n_hlt=%d' % (final_rows, n_dis, n_hlt))
print('invalid_ca=%d  invalid_thal=%d  mode_ca=%d  mode_thal=%d' % (invalid_ca, invalid_thal, mode_ca, mode_thal))
print('acc=%.1f%%  f1=%.3f' % (acc*100, f1))
