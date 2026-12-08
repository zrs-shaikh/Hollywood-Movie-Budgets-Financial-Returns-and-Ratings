#descriptive statistics
descriptive_statistics = df_financial.describe()
print(descriptive_statistics)

#compare the budget and revenue of valid movies
financial_stats = df_financial[
   ['budget', 'revenue']
].agg([
   'count',
   'mean',
   'median',
   'std',
   'min',
   'max',
   'skew'
]).T


financial_stats['Q1'] = df_financial[
   ['budget', 'revenue']
].quantile(0.25)


financial_stats['Q3'] = df_financial[
   ['budget', 'revenue']
].quantile(0.75)


financial_stats['IQR'] = (
   financial_stats['Q3'] - financial_stats['Q1'])
print(financial_stats.round(2))

#Spearman correlation
from scipy import stats


rho, p_value = stats.spearmanr(
   df_financial['budget'],
   df_financial['revenue']
)


print("Spearman Correlation:", rho)
print("P-value:", p_value)


if p_value < 0.05:
   print("Reject H0: Significant association exists.")
else:
   print("Fail to reject H0: Insufficient evidence of an association.")

#Mann-Whitney U Test
from scipy import stats


median_budget = df_financial['budget'].median()


low_budget = df_financial[
   df_financial['budget'] <= median_budget
]['revenue']


high_budget = df_financial[
   df_financial['budget'] > median_budget
]['revenue']


u_stat, p_value = stats.mannwhitneyu(
   low_budget,
   high_budget,
   alternative='two-sided'
)


print("MANN-WHITNEY U TEST")
print("U-statistic:", u_stat)
print("P-value:", p_value)


if p_value < 0.05:
   print("Reject H0: Significant difference in revenue.")
else:
   print("Fail to reject H0: No significant difference established.")
