#Visualization 1: Scatter plot comparing Production Budget against Box Office Revenue 
sns.set_theme(style="whitegrid", context="talk")


#profitability
df_financial['profit'] = df_financial['revenue'] - df_financial['budget']
df_financial['roi'] = (df_financial['profit'] / df_financial['budget']) * 100
df_financial['is_profitable'] = np.where(df_financial['profit'] > 0, 'Profitable', 'Loss')


bins = [10_000, 1_000_000, 15_000_000, 50_000_000, np.inf]
labels = ['Indie (<$1M)', 'Low (1M-15M)', 'Mid (15M-50M)', 'Blockbuster (>$50M)']
df_financial['budget_tier'] = pd.cut(df_financial['budget'], bins=bins, labels=labels)


fig, ax = plt.subplots(figsize=(10, 7), dpi=300)


sns.scatterplot(
   data=df_financial,
   x='budget',
   y='revenue',
   hue='is_profitable',
   style='is_profitable',
   palette={'Profitable': '#0072B2', 'Loss': '#D55E00'},
   #markers={'Profitable': 'o', 'Loss': 'X'},
   alpha=0.55,
   s=35,
   ax=ax)


x_min = min(1e4, df_financial['budget'].min() * 0.8)
x_max = max(1e9, df_financial['budget'].max() * 1.3)
y_min = min(1e4, df_financial['revenue'].min() * 0.8)
y_max = max(5e9, df_financial['revenue'].max() * 1.3)


line_start = min(x_min, y_min)
line_end = max(x_max, y_max)


ax.plot(
   [line_start, line_end],
   [line_start, line_end],
   '--',
   color='black',
   linewidth=1.5,
   label='Break-Even (Revenue = Budget)')


ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xlim(x_min, x_max)
ax.set_ylim(y_min, y_max)


#Format axes as currency
formatter = ticker.FuncFormatter(
   lambda x, pos: f'${x/1e9:,.0f}B' if x >= 1e9 else (f'${x/1e6:,.0f}M' if x >= 1e6 else f'${x/1e3:,.0f}K'))
ax.xaxis.set_major_formatter(formatter)
ax.yaxis.set_major_formatter(formatter)


ax.set_title('Production Budget vs. Box Office Revenue', fontweight='bold', pad=15)
ax.set_xlabel('Production Budget')
ax.set_ylabel('Box Office Revenue')


ax.legend(
   title='Outcome',
   fontsize=10,
   title_fontsize=11,
   markerscale=0.8,
   labelspacing=0.35,
   borderpad=0.5,
   frameon=True)


plt.tight_layout()
plt.show()

#Visualization 2:A boxplot showing ROI distribution by budget tier 
fig, ax = plt.subplots(figsize=(10, 6), dpi=300)


sns.boxplot(
   data=df_financial,
   x='roi',
   y='budget_tier',
   hue='budget_tier',
   palette='viridis',
   legend=False,
   showfliers=False,  
   ax=ax
)


ax.axvline(0, color='#e74c3c', linestyle='--', linewidth=1.5, label='0% ROI (Break-Even)')
ax.set_title('Return on Investment (ROI) Distribution by Budget Tier', fontweight='bold', pad=15)
ax.set_xlabel('Return on Investment (ROI %)')
ax.set_ylabel('Budget Tier')
ax.legend()
plt.tight_layout()
plt.show()

#Visualization 3: A bar chart of total net profit by genre
def extract_genres(val):
   if pd.isna(val) or str(val).strip() in ("", "[]"):
       return ["Unknown"]
   found = re.findall(r"['\"]name['\"]\s*:\s*['\"]([^'\"]+)['\"]", str(val))
   return found if found else ["Unknown"]


df_financial["genre_list"] = df_financial["genres"].apply(extract_genres)


df_genres = (
   df_financial[["profit", "genre_list"]]
   .explode("genre_list")
   .rename(columns={"genre_list": "genre"})
   .reset_index(drop=True)
)
df_genres = df_genres[df_genres["genre"].to_numpy() != "TV Movie"].copy()


genre_totals = (
   df_genres.groupby("genre", as_index=False)
   .agg(
       total_profit_b=("profit", lambda s: s.sum() / 1e9),
       count=("profit", "size"),
   )
   .sort_values("total_profit_b", ascending=False)
   .reset_index(drop=True))


fig, ax = plt.subplots(figsize=(11, 8.5), dpi=300)


bar_colors = [
   "#0072B2" if x >= 0 else "#D55E00" for x in genre_totals["total_profit_b"]
]
ax.barh(
   genre_totals["genre"],
   genre_totals["total_profit_b"],
   color=bar_colors,
   height=0.72,
)


ax.axvline(0, color="black", linestyle="--", linewidth=1)
ax.invert_yaxis()  


ax.set_title(
   "Total Net Profit by Genre",
   fontsize=16,
   fontweight="bold",
   pad=15,)
ax.set_xlabel("Total Net Profit ($ Billions)")
ax.set_ylabel("Genre")


max_val = genre_totals["total_profit_b"].max()
min_val = genre_totals["total_profit_b"].min()
left_lim = min(0, min_val * 1.25) if min_val < 0 else 0
ax.set_xlim(left_lim, max_val * 1.24)


for i, row in genre_totals.iterrows():
   val = row["total_profit_b"]
   offset = max_val * 0.015 if val >= 0 else -max_val * 0.015
   ha = "left" if val >= 0 else "right"
   abs_val = abs(val)
   formatted = f"${abs_val:.1f}B" if abs_val >= 1 else f"${abs_val * 1000:.0f}M"
   label_str = f"-{formatted}" if val < 0 else formatted
   ax.text(
       val + offset,
       i,
       f"{label_str} (n={int(row['count'])})",
       va="center",
       ha=ha,
       fontsize=10,
   )


plt.tight_layout()
plt.show()

#Visualization 4: Bar chart of median profit and profitability rate by release month
df_financial['release_date'] = pd.to_datetime(df_financial['release_date'], errors='coerce')
df_financial['release_month'] = df_financial['release_date'].dt.month


monthly = (
   df_financial.dropna(subset=['release_month'])
   .groupby('release_month', as_index=False)
   .agg(
       median_profit_m=('profit', lambda s: s.median() / 1e6),
       hit_rate=('profit', lambda s: (s > 0).mean() * 100),
       count=('profit', 'size')
   )
)


month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


fig, ax1 = plt.subplots(figsize=(11, 6), dpi=300)


bars = ax1.bar(monthly['release_month'], monthly['median_profit_m'], color='#009E73', alpha=0.8, label='Median Profit ($M)')
ax1.set_xticks(range(1, 13))
ax1.set_xticklabels(month_names)
ax1.set_ylabel('Median Net Profit ($ Millions)', color='#009E73', fontweight='bold')
ax1.set_title('Release Timing: Median Profit & Profitability Rate by Month', fontweight='bold', pad=15)


ax2 = ax1.twinx()
ax2.plot(monthly['release_month'], monthly['hit_rate'], color='#D55E00', marker='o', linewidth=2.5, label='Profitable Films (%)')
ax2.set_ylabel('Share of Profitable Films (%)', color='#D55E00', fontweight='bold')
ax2.set_ylim(0, 100)
ax2.grid(False)


plt.tight_layout()
plt.show()

#Visualization 5: a heatmap of mean net profit by audience rating & vote count
from matplotlib.colors import PowerNorm


vote_bins = [0, 100, 500, 2_000, 10_000, np.inf]
vote_labels = ["<100", "100–500", "500–2K", "2K–10K", "10K+"]


rating_bins = [0, 5.5, 6.5, 7.5, 10.0]
rating_labels = ["<5.5", "5.5–6.5", "6.5–7.5", "7.5+"]


df_eng["vote_tier"] = pd.cut(df_eng["vote_count"], bins=vote_bins, labels=vote_labels)
df_eng["rating_tier"] = pd.cut(df_eng["vote_average"], bins=rating_bins, labels=rating_labels)


pivot_profit = (
   df_eng.pivot_table(
       index="rating_tier",
       columns="vote_tier",
       values="profit",
       aggfunc=lambda s: s.mean() / 1e6,
       observed=False,
   )
   .sort_index(ascending=False)
)




annot_labels = pivot_profit.map(
   lambda x: "—" if pd.isna(x) else (f"${x/1e3:.2f}B" if abs(x) >= 1000 else f"${x:.1f}M")
)


fig, ax = plt.subplots(figsize=(11.5, 6.5), dpi=300)


sns.heatmap(
   pivot_profit,
   annot=annot_labels,
   fmt="",
   cmap="YlGn",
   norm=PowerNorm(gamma=0.55, vmin=pivot_profit.min().min(), vmax=pivot_profit.max().max()),
   linewidths=2.5,
   linecolor="white",
   annot_kws={"size": 12, "weight": "medium"},
   cbar_kws={
       "label": "Mean Net Profit ($ Millions)",
       "pad": 0.03,
       "aspect": 25,
   },
   ax=ax,)


ax.set_title(
   "Mean Net Profit by Audience Rating & Vote Count",
   fontsize=16,
   fontweight="bold",
   pad=16,
)
ax.set_xlabel("Vote Count Tier (Engagement / Hype)", labelpad=10)
ax.set_ylabel("Audience Rating Tier (Quality)", labelpad=10)
ax.tick_params(axis="both", labelsize=12, length=0)


for text in ax.texts:
   txt = text.get_text()
   if txt.endswith("B") or (txt.startswith("$") and txt.endswith("M") and float(txt[1:-1]) >= 300):
       text.set_color("white")
       text.set_fontweight("bold")
   else:
       text.set_color("#1f2937")


plt.tight_layout()
plt.show()

