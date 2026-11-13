# Fixed 50-feature schema (version 2)

Canonical registry: [config/features.json](../config/features.json).
Source definitions: [UCI Polish Companies Bankruptcy](https://archive.ics.uci.edu/dataset/365/polish+companies+bankruptcy+data), Tomczak (2016), [DOI](https://doi.org/10.24432/C5F600), CC BY 4.0.

UCI describes attributes as X1-X64; the original ARFF uses Attr1-Attr64. Use 5year.arff with the one-year target. Project names are descriptive aliases; consume supplied numeric columns, not recalculated financial statements.

## Selection policy

Keep the original four inputs first and add 46 in ascending source-column order. Cover profitability, leverage, liquidity, coverage, efficiency, growth and size. Exclude 14 documented alternatives to reduce selected redundancy, ambiguous definitions and unnecessary scope. No outcome-based ranking, model fitting, or claim of optimality is involved. These are 50 model inputs, not 50 independent financial facts; correlations remain.

All 50 are mandatory schema columns. Missing measurements may be blank/None and later imputed from training data. A missing column is an error. Do not append columns, rename them, or reorder the contract without a schema change.

## Ordered inputs

Definitions describe source columns. Ratios are numeric ratios, not multiplied by 100. Days retain day units. Source-scaled ratios retain documented scaling. Attr29 is already logarithmic; its base and asset currency are unspecified. Terms such as constant capital and the Attr57 expression follow UCI; do not silently substitute a different textbook formula.

| Order | Source | Project name | Group | Unit | Source definition |
| --- | --- | --- | --- | --- | --- |
| 1 | Attr1 | net_profit_to_assets | profitability | ratio | Net profit / total assets |
| 2 | Attr2 | total_liabilities_to_assets | leverage | ratio | Total liabilities / total assets |
| 3 | Attr4 | current_ratio | liquidity | ratio | Current assets / short-term liabilities |
| 4 | Attr6 | retained_earnings_to_assets | profitability | ratio | Retained earnings / total assets |
| 5 | Attr3 | working_capital_to_assets | liquidity | ratio | Working capital / total assets |
| 6 | Attr5 | net_liquid_resources_expense_days | liquidity | source_scaled_ratio | 365 * (cash + short-term securities + receivables - short-term liabilities) / (operating expenses - depreciation) |
| 7 | Attr7 | ebit_to_assets | profitability | ratio | EBIT / total assets |
| 8 | Attr8 | book_equity_to_liabilities | leverage | ratio | Book value of equity / total liabilities |
| 9 | Attr9 | sales_to_assets | efficiency | ratio | Sales / total assets |
| 10 | Attr11 | adjusted_gross_profit_to_assets | profitability | ratio | (Gross profit + extraordinary items + financial expenses) / total assets |
| 11 | Attr12 | gross_profit_to_short_term_liabilities | coverage | ratio | Gross profit / short-term liabilities |
| 12 | Attr13 | gross_profit_depreciation_to_sales | profitability | ratio | (Gross profit + depreciation) / sales |
| 13 | Attr16 | gross_profit_depreciation_to_liabilities | coverage | ratio | (Gross profit + depreciation) / total liabilities |
| 14 | Attr19 | gross_profit_to_sales | profitability | ratio | Gross profit / sales |
| 15 | Attr20 | inventory_to_sales_days | efficiency | days | 365 * inventory / sales |
| 16 | Attr21 | year_over_year_sales_ratio | growth | ratio | Sales in year n / sales in year n-1 |
| 17 | Attr22 | operating_profit_to_assets | profitability | ratio | Profit on operating activities / total assets |
| 18 | Attr23 | net_profit_to_sales | profitability | ratio | Net profit / sales |
| 19 | Attr24 | three_year_gross_profit_to_assets | profitability | ratio | Gross profit in 3 years / total assets |
| 20 | Attr25 | equity_less_share_capital_to_assets | leverage | ratio | (Equity - share capital) / total assets |
| 21 | Attr26 | net_profit_depreciation_to_liabilities | coverage | ratio | (Net profit + depreciation) / total liabilities |
| 22 | Attr28 | working_capital_to_fixed_assets | liquidity | ratio | Working capital / fixed assets |
| 23 | Attr29 | log_total_assets | size | log_source_assets | Logarithm of total assets (base and currency not specified by UCI) |
| 24 | Attr30 | liabilities_less_cash_to_sales | leverage | ratio | (Total liabilities - cash) / sales |
| 25 | Attr31 | gross_profit_interest_to_sales | profitability | ratio | (Gross profit + interest) / sales |
| 26 | Attr32 | current_liabilities_to_cost_days | efficiency | days | 365 * current liabilities / cost of products sold |
| 27 | Attr33 | operating_expenses_to_short_term_liabilities | coverage | ratio | Operating expenses / short-term liabilities |
| 28 | Attr34 | operating_expenses_to_liabilities | coverage | ratio | Operating expenses / total liabilities |
| 29 | Attr35 | sales_profit_to_assets | profitability | ratio | Profit on sales / total assets |
| 30 | Attr36 | total_sales_to_assets | efficiency | ratio | Total sales / total assets |
| 31 | Attr38 | constant_capital_to_assets | leverage | ratio | Constant capital / total assets |
| 32 | Attr39 | sales_profit_to_sales | profitability | ratio | Profit on sales / sales |
| 33 | Attr40 | cash_like_current_ratio | liquidity | ratio | (Current assets - inventory - receivables) / short-term liabilities |
| 34 | Attr41 | liabilities_to_scaled_operating_surplus | coverage | source_scaled_ratio | Total liabilities / ((profit on operating activities + depreciation) * (12 / 365)) |
| 35 | Attr42 | operating_profit_to_sales | profitability | ratio | Profit on operating activities / sales |
| 36 | Attr44 | receivables_to_sales_days | efficiency | days | 365 * receivables / sales |
| 37 | Attr45 | net_profit_to_inventory | profitability | ratio | Net profit / inventory |
| 38 | Attr46 | quick_ratio | liquidity | ratio | (Current assets - inventory) / short-term liabilities |
| 39 | Attr47 | inventory_to_cost_days | efficiency | days | 365 * inventory / cost of products sold |
| 40 | Attr50 | current_assets_to_liabilities | liquidity | ratio | Current assets / total liabilities |
| 41 | Attr51 | short_term_liabilities_to_assets | leverage | ratio | Short-term liabilities / total assets |
| 42 | Attr53 | equity_to_fixed_assets | leverage | ratio | Equity / fixed assets |
| 43 | Attr54 | constant_capital_to_fixed_assets | leverage | ratio | Constant capital / fixed assets |
| 44 | Attr56 | sales_less_cost_to_sales | profitability | ratio | (Sales - cost of products sold) / sales |
| 45 | Attr57 | net_quick_assets_to_adjusted_sales | liquidity | ratio | (Current assets - inventory - short-term liabilities) / (sales - gross profit - depreciation) |
| 46 | Attr58 | total_costs_to_total_sales | efficiency | ratio | Total costs / total sales |
| 47 | Attr59 | long_term_liabilities_to_equity | leverage | ratio | Long-term liabilities / equity |
| 48 | Attr61 | sales_to_receivables | efficiency | ratio | Sales / receivables |
| 49 | Attr62 | short_term_liabilities_to_sales_days | efficiency | days | 365 * short-term liabilities / sales |
| 50 | Attr64 | sales_to_fixed_assets | efficiency | ratio | Sales / fixed assets |

## Excluded source attributes

These are scope choices, not measured statistical findings. Denominator concerns are algebraic possibilities, not observed missingness claims. Abhilash still profiles the selected columns.

| Source | Reason |
| --- | --- |
| Attr10 | Equity/assets overlaps the balance-sheet leverage information in Attr2; avoid the potential complement relation. |
| Attr14 | Gross profit plus interest/assets overlaps the EBIT/assets concept retained as Attr7. |
| Attr15 | The documented expression is 365 divided by retained Attr16, where defined. |
| Attr17 | Reciprocal of retained Attr2, where defined. |
| Attr18 | Gross profit/assets overlaps retained profit/assets measures; omit this additional variant to meet the 50-input scope. |
| Attr27 | Operating profit/financial expenses adds an expense denominator that can be zero or small; retain broader operating-profit and debt-coverage measures. |
| Attr37 | Quick assets/long-term liabilities adds a denominator that can be zero without long-term debt; retain Attr46 and Attr59 for these aspects. |
| Attr43 | Combined receivables and inventory days overlaps the retained Attr44 and Attr20 components. |
| Attr48 | UCI labels this EBITDA but describes operating profit minus depreciation; exclude this ambiguous definition rather than silently correct it. |
| Attr49 | Same EBITDA-versus-minus-depreciation ambiguity as Attr48. |
| Attr52 | Short-term liabilities/cost days closely overlaps current liabilities/cost days retained as Attr32. |
| Attr55 | Absolute working capital lacks currency/scale context; keep normalized measures Attr3 and Attr28. |
| Attr60 | Sales/inventory is the reciprocal transformation 365/Attr20, where defined. |
| Attr63 | Sales/short-term liabilities is the reciprocal transformation 365/Attr62, where defined. |

## Integration and limitations

contracts.py derives FEATURE_COLUMNS, SOURCE_COLUMNS, FEATURE_MAPPING, PREPARED_COLUMNS and DEMO_COLUMNS from the JSON registry. Config points to the same file. Record its SHA-256 in split and model metadata; reject mismatches even if the feature count is unchanged.

CompanyProfile.features is a name-to-value mapping. Read values in FEATURE_COLUMNS order; metadata never enters the estimator. The demo template is a derived header, not a second authoritative feature list.

Increasing the input count does not guarantee higher accuracy. The original unweighted, unregularized logistic baseline remains unchanged. Simon checks training-only collinearity/rank and convergence, discloses unstable coefficient interpretations, and raises any necessary regularization proposal before changing the method. Do not silently drop any of the 50 inputs.

Version 2 replaces the four-input schema. Regenerate any old prepared datasets, models and threshold artifacts; do not reuse v1 artifacts or pad them with fabricated values. Demonstration values remain real held-out profiles, with missingness disclosed.
