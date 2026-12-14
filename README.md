# E-Commerce Landing Page A/B Test

**Marketing Analytics | Statistical Inference | Power BI**

## Project Overview

This project evaluates whether a redesigned landing page improves visitor engagement for **Maven Fuzzy Factory**, an e-commerce business featured in a Maven Analytics guided project.

The website manager identified an unusually high homepage bounce rate of approximately 60% and introduced a new landing page to a segment of paid search traffic. The objective was to determine whether the new page produced a statistically significant reduction in bounce rate compared with the original homepage.

Using Python, Pandas, NumPy and SciPy, I consolidated website activity into a session-level dataset, isolated the experiment population and calculated a 95% confidence interval for the difference in bounce rates. I then developed a Power BI dashboard to communicate the results and support a data-driven business recommendation.

## Key Findings

| Metric | Result |
| --- | ---: |
| Website sessions analysed | 4,577 |
| Total bounced sessions | 2,552 |
| Overall bounce rate | 55.76% |
| Original homepage bounce rate | 58.34% |
| New landing page bounce rate | 53.24% |
| **Absolute bounce rate reduction** | **5.10 percentage points** |
| **Relative bounce rate reduction** | **8.74%** |
| 95% confidence interval for the reduction | 2.22 to 7.97 percentage points |
| Statistical significance at the 5% level | Yes, under the test assumptions |

The new landing page recorded a lower bounce rate, and the confidence interval excluded zero, providing statistical evidence of improved visitor engagement under the assumptions of the analysis.

## Power BI Dashboard

![Power BI dashboard showing landing page A/B test results, visitor engagement and the 95% confidence interval](pictures/AB%20Test%20Screenshot.png)

The dashboard presents the experiment results in a business-focused format through:

- KPI cards summarising bounce rate reduction, relative improvement, margin of error, overall bounce rate and session volumes.
- A comparison of bounce rates for the control and variant landing pages.
- A stacked bar chart showing bounced and non-bounced session counts.
- A confidence interval visualisation with a zero-change reference line.
- An experiment recommendation based on the observed results.

**Sign convention:** The dashboard expresses the change as variant minus control (−5.10 percentage points), whereas the Python notebook expresses the reduction as control minus variant (+5.10 percentage points). Both represent the same improvement.

## Business Objectives

1. Identify eligible website sessions within the landing page experiment period.
2. Compare the bounce rates of the original homepage and the experimental landing page.
3. Quantify the absolute and relative reduction in bounce rate.
4. Determine whether the observed difference is statistically significant at the 95% confidence level.
5. Communicate the findings through a Power BI dashboard and recommend appropriate next steps.

## Tools and Technologies

| Tool | Application |
| --- | --- |
| Python | Data preparation and statistical analysis |
| Pandas | Data cleaning, joins, filtering and aggregation |
| NumPy | Numerical calculations and significance classification |
| SciPy | Calculation of the critical Z-value |
| Jupyter Notebook | Documenting the analytical workflow and results |
| Power BI | KPI reporting, data visualisation and business communication |

## Dataset

The project uses the **Maven Fuzzy Factory e-commerce dataset**, which contains historical website traffic, pageviews, transactions and product information.

| Dataset | Rows | Columns | Description |
| --- | ---: | ---: | --- |
| `website_sessions.csv` | 472,871 | 9 | Website sessions, acquisition channels, campaigns and devices |
| `website_pageviews.csv` | 1,188,124 | 4 | Individual pageviews and page URLs |
| `orders.csv` | 32,313 | 8 | Orders, purchase quantities, revenue and costs |
| `order_items.csv` | 40,025 | 7 | Individual items associated with orders |
| `order_item_refunds.csv` | 1,731 | 5 | Refunded order items |
| `products.csv` | 4 | 3 | Product information |

A data dictionary (`maven_fuzzy_factory_data_dictionary.csv`) is also loaded in the notebook.

Although all six tables were loaded during preprocessing, the session-level consolidation uses **website sessions, website pageviews and orders**. The remaining tables were not required for the bounce rate comparison.

## Experiment Design

| Parameter | Definition |
| --- | --- |
| Control group | Original homepage (`/home`) |
| Variant group | New landing page (`/lander-1`) |
| Test period | 19 June 2012 – 27 July 2012 |
| Traffic source | `gsearch` |
| Campaign | `nonbrand` |
| Primary metric | Bounce rate |
| Unit of analysis | Website session |
| Confidence level | 95% |
| Significance level | 5% ($\alpha = 0.05$) |
| Control sample size | 2,261 sessions |
| Variant sample size | 2,316 sessions |

A **bounce** is defined as a website session containing exactly one pageview. Lower bounce rates indicate a greater proportion of sessions progressing beyond the initial page.

The start of the test was identified using the first recorded visit to `/lander-1`, corresponding to `website_pageview_id = 23504` on 19 June 2012. The notebook applies an exclusive session-date cutoff of 28 July 2012.

## Data Preparation and Analytical Workflow

### 1. Data cleaning and validation

- Loaded the CSV datasets and inspected their dimensions and data types.
- Converted `created_at` columns to datetime format.
- Used the website session ID as the key for integrating website activity and order information.

### 2. Session-level dataset consolidation

Pageviews were sorted chronologically to identify the first recorded page for each website session. Pageviews and orders were then aggregated by `website_session_id`.

Left joins retained all sessions, including those that did not result in a purchase. The `validate="one_to_one"` argument was used to detect unexpected duplicate matching keys when joining session-level summaries.

Missing numeric values in the aggregated fields were replaced with zero.

Selected engineered features included:

| Feature | Definition |
| --- | --- |
| `landing_page` | First recorded page URL in a session |
| `first_pageview_id` | Identifier of the first pageview |
| `total_pageviews` | Number of pageviews in the session |
| `total_orders` | Number of distinct orders |
| `total_revenue` | Sum of order prices |
| `total_cost` | Sum of cost of goods sold |
| `total_items` | Sum of items purchased |
| `converted` | 1 if the session generated at least one order; otherwise 0 |
| `bounced` | 1 if the session contained exactly one pageview; otherwise 0 |
| `gross_profit` | Total revenue minus total cost |
| `date`, `year`, `month`, `year_month` | Date components for time-based filtering and analysis |

### 3. Experiment population filtering

The website sessions were filtered to include only nonbrand `gsearch` traffic before 28 July 2012.

```python
filtered_sessions = session_data[
    (session_data["date"] < date(2012, 7, 28)) &
    (session_data["utm_source"] == "gsearch") &
    (session_data["utm_campaign"] == "nonbrand")
].copy()
```

Pageview records before the first appearance of the new landing page were excluded. The remaining pageviews were joined to the filtered sessions using an inner join, with `validate="many_to_one"` to verify the expected relationship.

### 4. Bounce rate calculation

The eligible pageviews were sorted by session ID and pageview ID, then grouped to extract the first retained page URL and count the retained pageviews per session.

```python
landing_page_summary = (
    landing_test_data
    .sort_values(["website_session_id", "website_pageview_id"])
    .groupby("website_session_id")
    .agg(
        landing_page=("pageview_url", "first"),
        total_pageviews=("website_pageview_id", "count")
    )
    .reset_index()
)

landing_page_summary["bounced"] = (
    landing_page_summary["total_pageviews"] == 1
).astype(int)
```

The notebook verified that each session appeared only once in the summary and that the resulting population contained the two landing pages being compared.

Sessions were grouped by landing page to calculate total sessions, bounced sessions and the mean of the binary bounce indicator.

### 5. Statistical significance

A two-sided 95% confidence interval for the difference between two proportions was calculated using a normal approximation and an unpooled standard error. Statistical significance was assessed by determining whether the interval excluded zero.

## Statistical Methodology

### Hypotheses

- **Null hypothesis ($H_0$):** The bounce rates of the original and new landing pages are equal.
- **Alternative hypothesis ($H_1$):** The bounce rates differ.

The business objective is a reduction in bounce rate. The notebook uses a two-sided interval to assess whether a difference exists and then interprets its direction.

Let $p_c$ and $p_v$ denote the observed bounce rates of the control and variant, and $n_c$ and $n_v$ their respective sample sizes.

### Bounce rate

$$
\hat{p} = \frac{\text{Bounced Sessions}}{\text{Total Sessions}}
$$

The proportion of non-bounced sessions is:

$$
1-\hat{p}
$$

### Point estimate (absolute reduction)

$$
\Delta = p_c - p_v
$$

A positive value indicates that the variant has a lower bounce rate than the control.

$$
\Delta \approx 0.05099 = 5.10\text{ percentage points}
$$

### Relative bounce rate reduction

$$
\text{Relative Reduction} = \frac{p_c-p_v}{p_c}\times 100\%
$$

Relative reduction: **8.74%**.

### Critical Z-value

For a 95% confidence level, $\alpha = 0.05$.

$$
z_{1-\alpha/2}=\Phi^{-1}(0.975)\approx 1.96
$$

The critical value was obtained using `scipy.stats.norm.ppf`.

### Standard error

$$
SE = \sqrt{\frac{p_c(1-p_c)}{n_c}+\frac{p_v(1-p_v)}{n_v}}
$$

Calculated standard error: approximately **0.01466**.

### Margin of error

$$
ME = z_{1-\alpha/2}\times SE
$$

Calculated margin of error: approximately **±2.87 percentage points**.

### 95% confidence interval

$$
CI_{\text{95\%}} = \Delta \pm ME
$$

The estimated reduction lies within a 95% confidence interval of **2.22 to 7.97 percentage points** (rounded).

Under the assumptions of the analysis, the interval excludes zero, so the null hypothesis of equal bounce rates can be rejected at the 5% significance level using this interval-based decision rule.

## Results and Interpretation

### Landing page performance

| Metric | Control (`/home`) | Variant (`/lander-1`) |
| --- | ---: | ---: |
| Total sessions | 2,261 | 2,316 |
| Bounced sessions | 1,319 | 1,233 |
| Non-bounced sessions | 942 | 1,083 |
| Bounce rate | 58.34% | **53.24%** |
| Non-bounce rate | 41.66% | **46.76%** |

### Statistical results

| Statistical measure | Value |
| --- | ---: |
| Point estimate (control − variant) | +5.10 pp |
| Critical Z-value | 1.9600 |
| Standard error | 0.01466 |
| Margin of error | ±2.87 pp |
| Lower confidence limit | +2.22 pp |
| Upper confidence limit | +7.97 pp |
| Statistically significant | Yes, under the test assumptions |

*pp = percentage points. Confidence limits were calculated using unrounded proportions and rounded only for display.*

The new landing page recorded an absolute reduction of 5.10 percentage points, equivalent to an 8.74% reduction relative to the original homepage. The confidence interval is entirely positive when expressed as control minus variant, supporting a lower bounce rate for `/lander-1`.

This is evidence of improved engagement, not evidence of increased sales or revenue.

## Business Recommendation

Consider adopting `/lander-1` for eligible nonbrand paid search traffic, subject to confirming the validity of the experiment and ensuring that downstream commercial performance is not adversely affected.

Before a wider rollout, further analysis should evaluate purchase conversion, revenue per session and customer progression through the conversion funnel to establish whether improved engagement translates into greater commercial value.

## Limitations and Future Work

- **Experiment validity:** Random assignment and the absence of allocation or selection bias were not independently verified in the notebook. The confidence interval assumes independent observations and an appropriate comparison between groups.
- **Repeat visitors:** The analysis uses sessions rather than unique users. Repeated sessions by the same user may violate the independence assumption.
- **Test boundary:** The notebook filters pageviews by ID before deriving the final session summary. Sessions spanning the start boundary could have their earlier pageviews omitted; a robustness check should classify sessions using their original first pageview and retain their complete pageview histories.
- **Scope:** Findings apply to the selected nonbrand `gsearch` traffic and historical test period, rather than all website visitors or current customer behaviour.
- **Commercial impact:** Conversion, revenue and gross profit features were prepared, but their treatment effects were not evaluated in this experiment.
- **Further analysis:** Device-level segmentation, allocation-balance checks, purchase conversion analysis and revenue-per-session comparisons would strengthen the business recommendation.

## Reproducing the Analysis

The analytical workflow is documented in the Jupyter notebook `Landing Page AB Page.ipynb`.

1. Download the Maven Fuzzy Factory dataset from the original project resources.
2. Install the required Python packages:

   ```bash
   pip install pandas numpy scipy jupyter
   ```

3. Open the notebook in Jupyter Notebook, JupyterLab or VS Code.
4. Update the `data_path` variable to point to the directory containing the CSV files and data dictionary. For example:

   ```python
   from pathlib import Path

   data_path = Path("data")
   ```

5. Run the notebook cells in order to reproduce the session-level dataset, traffic filters, bounce rate calculations and statistical confidence interval.

The dashboard preview above provides a view of the final Power BI report without requiring Power BI Desktop.

## Acknowledgements

This project is based on the [Landing Page A/B Test guided project by Maven Analytics](https://app.mavenanalytics.io/guided-projects/8c4fe9d3-e71c-4333-82a6-0c06ff1557a1#projectBrief) and the associated Maven Fuzzy Factory dataset.

The Python implementation, session-level data preparation, statistical analysis and Power BI dashboard are presented as my portfolio implementation of the guided business case.
