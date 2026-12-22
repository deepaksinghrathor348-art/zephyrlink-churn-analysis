## Customer churn analysis (run each block with Ctrl+Enter in Spyder)

#%% 0. Setup and load
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

DATA = 'zephyrlink_customers_nov2026.csv'
PALETTE = ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#56B4E9', '#D55E00']
plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})

df = pd.read_csv(DATA, parse_dates=['SignupDate', 'ChurnDate'])
SNAPSHOT = pd.Timestamp('2026-11-30')
print(df.shape)                                    # (5000, 20)

#%% 1. Data checks
has_date = df['ChurnDate'].notna()
expected = df['MonthlyChargeINR'] * df['TenureMonths']
checks = {
    'Each CustomerID appears once': df['CustomerID'].is_unique,
    'ChurnDate filled in exactly when Churned is Yes': ((df['Churned'] == 'Yes') == has_date).all(),
    'No ChurnDate before SignupDate': (df.loc[has_date, 'ChurnDate'] >= df.loc[has_date, 'SignupDate']).all(),
    'Nothing after 30 Nov 2026': df[['SignupDate', 'ChurnDate']].max().max() <= SNAPSHOT,
    'TotalChargesINR matches monthly charge x tenure': ((df['TotalChargesINR'] - expected).abs() <= 0.05 * expected).all(),
}
for name, ok in checks.items():
    print('PASS' if ok else 'FAIL', '-', name)          # sab PASS aana chahiye
for c in ['ContractType', 'PaymentMethod']:
    print(df[c].value_counts().to_dict())               # 3 contract, 4 payment

#%% 2. Overall churn rate
left = df['Churned'] == 'Yes'
print(f'Customers: {len(df):,} | left: {left.sum():,} | overall churn: {left.mean():.2%}')   # 1,057 | 21.14%

#%% 3. Monthly churn rate and MRR lost (Dec 2025 to Nov 2026)
rows = []
for start in pd.date_range('2025-12-01', '2026-11-01', freq='MS'):
    end = start + pd.offsets.MonthBegin(1)
    active = ((df['SignupDate'] < start) & (df['ChurnDate'].isna() | (df['ChurnDate'] >= start))).sum()
    new = ((df['SignupDate'] >= start) & (df['SignupDate'] < end)).sum()
    gone = (df['ChurnDate'] >= start) & (df['ChurnDate'] < end)
    rows.append({'month': start.strftime('%Y-%m'), 'active_at_start': active, 'new_signups': new,
                 'left': gone.sum(), 'mrr_lost': df.loc[gone, 'MonthlyChargeINR'].sum()})
monthly = pd.DataFrame(rows)
monthly['churn_rate_%'] = (monthly['left'] / monthly['active_at_start'] * 100).round(2)
# months link up: active + new - left = next month's active
print(monthly)
nxt = (monthly['active_at_start'] + monthly['new_signups'] - monthly['left']).iloc[:-1].values
print('Months link up:', (nxt == monthly['active_at_start'].iloc[1:].values).all())      # True

#%% 4. MRR, ARPU, CLV
GROSS_MARGIN = 0.60
avg_monthly_churn = monthly['left'].sum() / monthly['active_at_start'].sum()     # not the average of 12 rates
active_now = df[df['Churned'] == 'No']
MRR = active_now['MonthlyChargeINR'].sum()
ARPU = MRR / len(active_now)
lifetime = 1 / avg_monthly_churn
CLV = ARPU * GROSS_MARGIN / avg_monthly_churn
print(f'12-month monthly churn : {avg_monthly_churn:.3%}   ({monthly["left"].sum()} / {monthly["active_at_start"].sum()})')   # 1.803%
print(f'MRR lost (12 months)   : Rs {monthly["mrr_lost"].sum():,}')                                                       # 640,954
print(f'MRR on 30 Nov 2026     : Rs {MRR:,}')                                                                             # 3,759,785
print(f'ARPU                   : Rs {ARPU:,.0f}')                                                                         # 954
print(f'Lifetime               : {lifetime:.1f} months')                                                                  # 55.5
print(f'CLV                    : Rs {CLV:,.0f}')                                                                          # 31,733

#%% 5. Churn by group (function)
df['TenureBand'] = pd.cut(df['TenureMonths'], bins=[-1, 6, 12, 24, 100], labels=['0-6', '7-12', '13-24', '25+'])

def churn_by(column):
    out = df.groupby(column, observed=True).agg(customers=('CustomerID', 'size'),
                                                left=('Churned', lambda s: (s == 'Yes').sum()))
    out['churn_rate_%'] = out['left'] / out['customers'] * 100
    return out

for col in ['ContractType', 'TenureBand', 'PaymentMethod']:
    t = churn_by(col)
    print(t.round(1), '\n', 'total customers', t['customers'].sum(), '| total left', t['left'].sum(), '\n')   # 5000 | 1057

#%% 6. Chart 1: bar chart (churn by contract type)
table = churn_by('ContractType').sort_values('churn_rate_%', ascending=False)
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(table.index, table['churn_rate_%'], color=PALETTE[0], width=0.55)
for bar, (_, row) in zip(bars, table.iterrows()):
    ax.annotate(f"{row['churn_rate_%']:.1f}%\nn = {int(row['customers']):,}",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                ha='center', va='bottom', fontsize=9, xytext=(0, 2), textcoords='offset points')
ax.set_ylim(0, table['churn_rate_%'].max() * 1.3)
ax.set_xlabel('Contract type')
ax.set_ylabel('Customers who left (%)')
ax.set_title('Month-to-month customers leave five times as often as two-year customers')
plt.tight_layout()
fig.savefig('chart1_churn_by_contract.png', dpi=160)
plt.show()

#%% 7. Chart 2: box plot (tenure of leavers vs stayers)
leavers = df.loc[df['Churned'] == 'Yes', 'TenureMonths']
stayers = df.loc[df['Churned'] == 'No', 'TenureMonths']
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.boxplot([leavers, stayers], patch_artist=True, widths=0.5,
           boxprops={'facecolor': '#D7E9F5', 'edgecolor': PALETTE[0]},
           medianprops={'color': PALETTE[5], 'linewidth': 2})
ax.set_xticks([1, 2])
ax.set_xticklabels([f'Left\n(n = {len(leavers):,}, median {leavers.median():.0f})',
                    f'Still customers\n(n = {len(stayers):,}, median {stayers.median():.0f})'])
ax.set_ylabel('Tenure (months)')
ax.set_title('Customers who leave do so early: median tenure 5 months against 10')
plt.tight_layout()
fig.savefig('chart2_tenure_boxplot.png', dpi=160)
plt.show()

#%% 8. Chart 3: heatmap (contract type x payment method)
rate = df.assign(left=(df['Churned'] == 'Yes') * 100).pivot_table(
    index='ContractType', columns='PaymentMethod', values='left', aggfunc='mean')
size = df.pivot_table(index='ContractType', columns='PaymentMethod', values='CustomerID', aggfunc='count')
rate = rate.loc[['Month-to-month', 'One year', 'Two year'], ['Cash at store', 'Net banking', 'UPI AutoPay', 'Credit card']]
size = size.loc[rate.index, rate.columns]
fig, ax = plt.subplots(figsize=(8, 4))
im = ax.imshow(rate.values, cmap='Blues', vmin=0, vmax=40)
ax.set_xticks(range(rate.shape[1])); ax.set_xticklabels(rate.columns)
ax.set_yticks(range(rate.shape[0])); ax.set_yticklabels(rate.index)
for i in range(rate.shape[0]):
    for j in range(rate.shape[1]):
        v = rate.iloc[i, j]
        ax.text(j, i, f'{v:.0f}%\n(n = {size.iloc[i, j]:,})', ha='center', va='center', fontsize=9,
                color='white' if v > 22 else 'black')
fig.colorbar(im, ax=ax, label='Customers who left (%)')
ax.set_title('Month-to-month cash payers leave most: 38% against 7% on two-year', fontsize=11)
plt.tight_layout()
fig.savefig('chart3_churn_heatmap.png', dpi=160)
plt.show()

#%% 9. Chart 4 (extra): monthly churn rate line
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.plot(monthly['month'], monthly['churn_rate_%'], marker='o', color=PALETTE[0])
ax.axhline(avg_monthly_churn * 100, color=PALETTE[5], linestyle='--', label=f'12-month average {avg_monthly_churn:.1%}')
ax.set_ylim(0, 3)
ax.set_ylabel('Monthly churn rate (%)')
ax.set_title('Monthly churn stays between 1.4% and 2.3% with no clear trend')
ax.legend(frameon=False)
plt.xticks(rotation=45)
plt.tight_layout()
fig.savefig('chart4_monthly_churn.png', dpi=160)
plt.show()
