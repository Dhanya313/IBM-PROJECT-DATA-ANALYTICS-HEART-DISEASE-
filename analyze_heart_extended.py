"""
Extended analysis for heart_dashboard_756137.html
Generates extra charts: QQ, log-transform, pair plot, Spearman heatmap,
numeric-vs-category, 3 scatter, pivot tables, multicollinearity (VIF),
stratified sample, CV table.  Saves all as base64 in heart_output/extra_charts.json
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from scipy import stats
from scipy.stats import chi2_contingency, ttest_ind, pearsonr, spearmanr
import json, os, warnings, base64, io, itertools
warnings.filterwarnings('ignore')

OUT = 'd:\\IBM_MCA\\heart_output'
os.makedirs(OUT, exist_ok=True)

C = {'dis':'#e05252','hlt':'#74b9d4','pur':'#c084b8','grd':'#e5e7eb','drk':'#6b4f7e','amb':'#f4a26b'}

def b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120, bbox_inches='tight')
    buf.seek(0)
    s = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return s

# ── Load & clean (same logic as analyze_heart.py) ────────────────────────────
raw = pd.read_csv('d:\\IBM_MCA\\heart.csv')
df  = raw.drop_duplicates().reset_index(drop=True)
df.loc[df['ca']   == 4, 'ca']   = np.nan
df.loc[df['thal'] == 0, 'thal'] = np.nan
df['ca'].fillna(int(df['ca'].mode()[0]), inplace=True)
df['thal'].fillna(int(df['thal'].mode()[0]), inplace=True)
df['ca']   = df['ca'].astype(int)
df['thal'] = df['thal'].astype(int)

# disease = 1 - target  → disease flag
df['disease'] = 1 - df['target']
dis = df[df['disease'] == 1]   # 138 patients with disease
hlt = df[df['disease'] == 0]   # 164 patients without

NUM  = ['age','trestbps','chol','thalach','oldpeak']
CAT  = ['sex','cp','fbs','restecg','exang','slope','ca','thal']
bins   = [0,40,50,60,70,100]
labels = ['<40','40-49','50-59','60-69','70+']
df['age_band'] = pd.cut(df['age'], bins=bins, labels=labels, right=False)

extra = {}

# ── 1. Q-Q plots (5 numerical cols) ─────────────────────────────────────────
fig, axes = plt.subplots(1, 5, figsize=(16, 3.5))
for ax, col in zip(axes, NUM):
    stats.probplot(df[col], dist='norm', plot=ax)
    ax.set_title(col, fontsize=10, fontweight='bold')
    ax.get_lines()[0].set(color=C['dis'], markersize=3, alpha=.6)
    ax.get_lines()[1].set(color=C['drk'], lw=1.5)
    ax.set_xlabel('Theoretical Quantiles', fontsize=8)
    ax.set_ylabel('Sample Quantiles', fontsize=8)
    ax.spines[['top','right']].set_visible(False)
fig.suptitle('Q-Q Plots — Numerical Columns (vs Normal Distribution)', fontsize=12, fontweight='bold', color=C['drk'])
extra['qq'] = b64(fig)

# ── 2. Log-transform: chol & oldpeak ─────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(11, 7))
for i, col in enumerate(['chol','oldpeak']):
    ax_raw = axes[i][0]
    ax_log = axes[i][1]
    ax_raw.hist(df[col], bins=25, color=C['pur'], alpha=.8, edgecolor='white')
    ax_raw.set_title(f'{col} — Original (skew={df[col].skew():.2f})', fontsize=10, fontweight='bold')
    ax_raw.set_ylabel('Count', fontsize=9)
    ax_raw.spines[['top','right']].set_visible(False)
    log_data = np.log1p(df[col])
    ax_log.hist(log_data, bins=25, color=C['hlt'], alpha=.8, edgecolor='white')
    ax_log.set_title(f'log1p({col}) — skew={log_data.skew():.2f}', fontsize=10, fontweight='bold')
    ax_log.set_ylabel('Count', fontsize=9)
    ax_log.spines[['top','right']].set_visible(False)
fig.suptitle('Log Transform: Before vs After', fontsize=12, fontweight='bold', color=C['drk'])
plt.tight_layout()
extra['log_transform'] = b64(fig)

# ── 3. Spearman heatmap ───────────────────────────────────────────────────────
sp_cols = NUM + ['disease']
sp_corr = df[sp_cols].corr(method='spearman').round(3)
fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(sp_corr.values, cmap='RdYlBu', vmin=-1, vmax=1)
ax.set_xticks(range(len(sp_cols))); ax.set_yticks(range(len(sp_cols)))
short = ['Age','RestBP','Chol','MaxHR','OldPeak','Disease']
ax.set_xticklabels(short, rotation=35, ha='right', fontsize=9)
ax.set_yticklabels(short, fontsize=9)
for i in range(len(sp_cols)):
    for j in range(len(sp_cols)):
        ax.text(j, i, f'{sp_corr.values[i,j]:.2f}', ha='center', va='center', fontsize=8,
                color='black' if abs(sp_corr.values[i,j]) < .6 else 'white')
plt.colorbar(im, ax=ax, fraction=.046, pad=.04)
ax.set_title('Spearman Correlation Heatmap', fontsize=12, fontweight='bold')
plt.tight_layout()
extra['spearman_heatmap'] = b64(fig)

# ── 4. 3 Scatter plots ────────────────────────────────────────────────────────
scatter_pairs = [('age','thalach'), ('oldpeak','thalach'), ('age','oldpeak')]
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for ax, (xc, yc) in zip(axes, scatter_pairs):
    ax.scatter(dis[xc], dis[yc], alpha=.5, color=C['dis'], s=20, label='Disease')
    ax.scatter(hlt[xc], hlt[yc], alpha=.5, color=C['hlt'], s=20, label='No Disease')
    ax.set_xlabel(xc, fontsize=10); ax.set_ylabel(yc, fontsize=10)
    ax.set_title(f'{xc} vs {yc}', fontsize=11, fontweight='bold')
    ax.legend(fontsize=8); ax.grid(color=C['grd'], lw=.6)
    ax.spines[['top','right']].set_visible(False)
fig.suptitle('Scatter Plots — Disease vs No Disease', fontsize=12, fontweight='bold', color=C['drk'])
plt.tight_layout()
extra['scatter3'] = b64(fig)

# ── 5. Numeric vs Category box plots (thalach, oldpeak by sex, cp) ───────────
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
combos = [('sex','thalach'), ('sex','oldpeak'), ('cp','thalach'), ('cp','oldpeak')]
xlabels = {
    'sex': {0:'Female',1:'Male'},
    'cp':  {0:'Typical',1:'Atypical',2:'Non-Ang',3:'Asymp'},
}
for ax, (cat, num) in zip(axes.flat, combos):
    groups = [df[df[cat]==k][num].values for k in sorted(df[cat].unique())]
    bp = ax.boxplot(groups, patch_artist=True,
                    medianprops=dict(color='white', lw=2),
                    flierprops=dict(marker='o', markersize=3, alpha=.4))
    colors_bp = [C['dis'], C['hlt'], C['pur'], C['amb']]
    for patch, color in zip(bp['boxes'], colors_bp):
        patch.set_facecolor(color)
    ax.set_xticklabels([xlabels[cat].get(k, str(k)) for k in sorted(df[cat].unique())], fontsize=9)
    ax.set_title(f'{num} by {cat}', fontsize=11, fontweight='bold')
    ax.set_ylabel(num, fontsize=9)
    ax.grid(axis='y', color=C['grd'], lw=.6)
    ax.spines[['top','right']].set_visible(False)
fig.suptitle('Numeric vs Categorical — Box Plots', fontsize=12, fontweight='bold', color=C['drk'])
plt.tight_layout()
extra['num_vs_cat'] = b64(fig)

# ── 6. Pair plot (5 numerical + disease colour) ───────────────────────────────
fig, axes = plt.subplots(5, 5, figsize=(14, 13))
for i, c1 in enumerate(NUM):
    for j, c2 in enumerate(NUM):
        ax = axes[i][j]
        if i == j:
            ax.hist(dis[c1], bins=14, color=C['dis'], alpha=.6, density=True)
            ax.hist(hlt[c1], bins=14, color=C['hlt'], alpha=.6, density=True)
        else:
            ax.scatter(dis[c2], dis[c1], alpha=.3, color=C['dis'], s=8)
            ax.scatter(hlt[c2], hlt[c1], alpha=.3, color=C['hlt'], s=8)
        if i == 4: ax.set_xlabel(c2, fontsize=7)
        if j == 0: ax.set_ylabel(c1, fontsize=7)
        ax.tick_params(labelsize=6)
        ax.spines[['top','right']].set_visible(False)
fig.suptitle('Pair Plot — Disease=Red, No Disease=Blue', fontsize=12, fontweight='bold', color=C['drk'])
plt.tight_layout()
extra['pair_plot'] = b64(fig)

# ── 7. Stratified sample bar (disease proportion by age band) ─────────────────
strat = df.groupby(['age_band','disease']).size().unstack(fill_value=0)
strat_pct = strat.div(strat.sum(axis=1), axis=0) * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(strat_pct)); w = .35
ax.bar(x-w/2, strat_pct.get(1, [0]*len(strat_pct)), w, color=C['dis'], label='Disease')
ax.bar(x+w/2, strat_pct.get(0, [0]*len(strat_pct)), w, color=C['hlt'], label='No Disease')
ax.set_xticks(x); ax.set_xticklabels(list(strat_pct.index), fontsize=10)
ax.set_ylabel('Proportion (%)'); ax.set_title('Stratified Sample: Disease % by Age Band', fontsize=12, fontweight='bold')
ax.legend(); ax.grid(axis='y', color=C['grd'], lw=.7)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
extra['stratified'] = b64(fig)

# ── 8. IQR & z-score outlier summary chart ───────────────────────────────────
outlier_data = []
for col in NUM:
    q1, q3 = df[col].quantile(.25), df[col].quantile(.75)
    iqr = q3 - q1
    n_iqr = int(((df[col] < q1-1.5*iqr) | (df[col] > q3+1.5*iqr)).sum())
    z = np.abs(stats.zscore(df[col]))
    n_z = int((z > 3).sum())
    outlier_data.append({'col': col, 'iqr': n_iqr, 'z': n_z})

fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(len(NUM)); w = .35
ax.bar(x-w/2, [o['iqr'] for o in outlier_data], w, color=C['dis'], label='IQR outliers')
ax.bar(x+w/2, [o['z']   for o in outlier_data], w, color=C['hlt'], label='Z-score >3')
ax.set_xticks(x); ax.set_xticklabels(NUM, fontsize=10)
ax.set_ylabel('Count'); ax.set_title('Outlier Counts: IQR (1.5×) vs Z-score (>3)', fontsize=12, fontweight='bold')
ax.legend(); ax.grid(axis='y', color=C['grd'], lw=.7)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
extra['outliers'] = b64(fig)

# ── 9. Pivot table chart: mean thalach by sex × disease ──────────────────────
pivot = df.groupby(['sex','disease'])['thalach'].mean().unstack()
fig, ax = plt.subplots(figsize=(6, 4))
x = np.arange(2); w = .35
ax.bar(x-w/2, pivot.get(1, [0,0]), w, color=C['dis'], label='Disease')
ax.bar(x+w/2, pivot.get(0, [0,0]), w, color=C['hlt'], label='No Disease')
ax.set_xticks(x); ax.set_xticklabels(['Female','Male'], fontsize=11)
ax.set_ylabel('Mean Max Heart Rate'); ax.set_title('Pivot: Mean thalach by Sex × Disease', fontsize=11, fontweight='bold')
ax.legend(); ax.grid(axis='y', color=C['grd'], lw=.7)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
extra['pivot_thalach'] = b64(fig)

# ── 10. Coefficient of Variation bar ─────────────────────────────────────────
cvs = [(col, round(df[col].std()/df[col].mean()*100, 1)) for col in NUM]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.barh([c[0] for c in cvs], [c[1] for c in cvs], color=C['pur'], edgecolor='white')
for i, (col, cv) in enumerate(cvs):
    ax.text(cv+0.3, i, f'{cv}%', va='center', fontsize=10)
ax.set_xlabel('CV (%)'); ax.set_title('Coefficient of Variation — Numerical Columns', fontsize=11, fontweight='bold')
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
extra['cv'] = b64(fig)

# ── 11. Multicollinearity (VIF) bar ──────────────────────────────────────────
# Approximate VIF = 1 / (1 - R²) for each variable regressed on others
from numpy.linalg import lstsq as nplsq
vif_vals = []
X = df[NUM].values.astype(float)
X_std = (X - X.mean(0)) / (X.std(0) + 1e-9)
for i in range(len(NUM)):
    y_col = X_std[:, i]
    X_other = np.delete(X_std, i, axis=1)
    coef, _, _, _ = nplsq(np.column_stack([np.ones(len(y_col)), X_other]), y_col, rcond=None)
    pred = np.column_stack([np.ones(len(y_col)), X_other]) @ coef
    ss_res = np.sum((y_col - pred)**2)
    ss_tot = np.sum((y_col - y_col.mean())**2)
    r2 = 1 - ss_res/ss_tot if ss_tot > 0 else 0
    vif = 1/(1-r2) if r2 < 1 else 999
    vif_vals.append(round(vif, 2))

fig, ax = plt.subplots(figsize=(7, 3.5))
colors_vif = [C['dis'] if v > 5 else C['hlt'] for v in vif_vals]
ax.barh(NUM, vif_vals, color=colors_vif, edgecolor='white')
ax.axvline(5, color='#888', ls='--', lw=1, label='VIF=5 threshold')
for i, v in enumerate(vif_vals):
    ax.text(v+0.05, i, str(v), va='center', fontsize=10)
ax.set_xlabel('VIF'); ax.set_title('Variance Inflation Factor (Multicollinearity)', fontsize=11, fontweight='bold')
ax.legend(fontsize=9); ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
extra['vif'] = b64(fig)

# ── Save ─────────────────────────────────────────────────────────────────────
# Also compute extended stats table (median, mode, SD, IQR, kurtosis)
ext_stats = []
for col in NUM:
    q1, q3 = df[col].quantile(.25), df[col].quantile(.75)
    iqr = q3 - q1
    z    = np.abs(stats.zscore(df[col]))
    n_z  = int((z > 3).sum())
    n_iqr= int(((df[col] < q1-1.5*iqr) | (df[col] > q3+1.5*iqr)).sum())
    ext_stats.append({
        'col': col,
        'mean':   round(df[col].mean(), 2),
        'median': round(df[col].median(), 2),
        'mode':   round(float(df[col].mode()[0]), 2),
        'std':    round(df[col].std(), 2),
        'iqr':    round(iqr, 2),
        'kurt':   round(df[col].kurtosis(), 3),
        'skew':   round(df[col].skew(), 3),
        'cv_pct': round(df[col].std()/df[col].mean()*100, 1),
        'n_iqr_outliers': n_iqr,
        'n_z_outliers':   n_z,
    })

# Pivot tables
piv1 = df.groupby(['sex','disease'])[['thalach','chol','oldpeak']].mean().round(1).reset_index()
piv2 = df.groupby(['age_band','disease'])['thalach'].agg(['mean','median','count']).round(1).reset_index()

# Spearman correlation with disease
sp_with_dis = {col: round(float(df[col].corr(df['disease'], method='spearman')), 3) for col in NUM+CAT}

payload = {
    'charts': extra,
    'ext_stats': ext_stats,
    'pivot_sex_disease': piv1.to_dict(orient='records'),
    'pivot_ageband_disease': piv2.to_dict(orient='records'),
    'sp_with_disease': sp_with_dis,
    'vif': dict(zip(NUM, vif_vals)),
    'outlier_data': outlier_data,
}

class _NpEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (np.floating,)): return float(o)
        if isinstance(o, np.ndarray): return o.tolist()
        return super().default(o)

out_path = os.path.join(OUT, 'extra_data.json')
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(payload, f, ensure_ascii=False, cls=_NpEncoder)

print('DONE  extra_data.json written')
print('Charts:', list(extra.keys()))
