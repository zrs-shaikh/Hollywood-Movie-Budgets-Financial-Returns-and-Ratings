#load the cleaned dataset via github link
url = "https://raw.githubusercontent.com/zrs-shaikh/Hollywood-Movie-Budgets-Financial-Returns-and-Ratings/main/movies_metadata_cleaned.csv"


df_clean = pd.read_csv(url)
#clean further more
df_financial = df_clean[
   (df_clean['budget'] > 0) &
   (df_clean['revenue'] > 0)
].copy()


df_financial['budget'] = pd.to_numeric(
   df_financial['budget'], errors='coerce'
)
df_financial['revenue'] = pd.to_numeric(
   df_financial['revenue'], errors='coerce'
)


before_count = len(df_financial)


# Keep only films with plausible budgets (and revenues) >= $10,000
df_financial = df_financial[
   (df_financial['budget'] >= 10_000) & (df_financial['revenue'] >= 10_000)
].copy()
