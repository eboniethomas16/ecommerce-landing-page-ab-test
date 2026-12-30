# E-Commerce Landing Page A/B Test | Analytics & Data Pipeline

**Marketing Analytics · Statistical Inference · Power BI · Python · Prefect · FastAPI · Docker · CI/CD**

[![E-commerce AB Test CI-CD](https://github.com/eboniethomas16/ecommerce-landing-page-ab-test/actions/workflows/ci.yml/badge.svg)](https://github.com/eboniethomas16/ecommerce-landing-page-ab-test/actions/workflows/ci.yml)

## Project Overview

This end-to-end portfolio project evaluates whether a redesigned landing page improves visitor engagement for **Maven Fuzzy Factory**, an e-commerce business featured in a [Maven Analytics guided project](https://app.mavenanalytics.io/guided-projects/8c4fe9d3-e71c-4333-82a6-0c06ff1557a1#projectBrief).

The website manager observed a homepage bounce rate of approximately 60% and introduced a new landing page for a portion of paid search traffic. I analysed the experiment using **Python, Pandas, NumPy and SciPy**, assessed the difference in bounce rates with a **95% confidence interval**, and created a **Power BI dashboard** to communicate the findings.

I then extended the analysis into a software engineering project: reusable transformations and automated tests, a **Prefect-orchestrated ETL pipeline**, a **FastAPI REST API** for accessing the results, **Docker** containerisation, and **GitHub Actions CI/CD**.

Together, these components demonstrate how an analytical business question can progress from raw data to a visual report and a reproducible, testable data service.

## End-to-End Architecture

```mermaid
flowchart TD
    A["Maven Fuzzy Factory CSV data"] --> B["Python / Jupyter analysis"]
    B --> C["Statistical results and 95% confidence interval"]
    C --> D["Power BI dashboard and business recommendation"]

    A --> E["Prefect-orchestrated ETL pipeline"]
    E --> F["Validate, transform and aggregate session data"]
    F --> G["Processed session facts and A/B metrics CSVs"]
    G --> H["FastAPI REST endpoints"]
    H --> I["Dockerised API / API consumers"]

    J["GitHub Actions: Ruff, Pytest, Docker build and publish"] -.-> E
    J -.-> I
```

**How the components connect:** The original notebook provides the statistical investigation behind the Power BI report. The newer pipeline independently processes the experiment data into reusable CSV outputs consumed by FastAPI. Both branches address the same A/B test; **an automatic refresh from Prefect or FastAPI into Power BI is not currently configured**. GitHub Actions validates the code and builds/publishes a container image; it does not deploy a publicly hosted API.

### Repository Contents

| Component | Purpose | Source |
| --- | --- | --- |
| Jupyter analysis | Session-level data preparation, hypothesis testing and confidence interval | [Analysis notebook](analysis/Landing%20Page%20AB%20Page.ipynb) |
| Power BI report | Interactive presentation of the experiment results | [Power BI dashboard (`.pbix`)](powerBI/AB%20Test%20Dashboard.pbix) |
| Data pipeline | Validated ETL tasks, transformations and processed CSV outputs | [Pipeline source](pipeline-api/) |
| FastAPI service | HTTP access to saved experiment metrics | [API source](pipeline-api/app/main.py) |
| Docker | Reproducible container image for the API | [Dockerfile](pipeline-api/Dockerfile) |
| CI/CD | Linting, formatting, testing and image publishing | [GitHub Actions workflow](.github/workflows/ci.yml) |

## Key Findings

| Metric | Result |
| --- | ---: |
| Website sessions analysed | 4,577 |
| Total bounced sessions | 2,552 |
| Overall bounce rate | 55.76% |
| Original homepage (`/home`) bounce rate | 58.34% |
| New landing page (`/lander-1`) bounce rate | 53.24% |
| **Absolute bounce rate reduction** | **5.10 percentage points** |
| **Relative bounce rate reduction** | **8.74%** |
| 95% confidence interval for the reduction | **2.22 to 7.97 percentage points** |
| Statistically significant at the 5% level | Yes, under the test assumptions |

The new page recorded a lower bounce rate. Because the two-sided 95% confidence interval for **control minus variant** excludes zero, the analysis provides statistical evidence of improved engagement, subject to its assumptions. This does **not**, on its own, demonstrate increased sales or revenue.

## Power BI Dashboard & Business Reporting

![Power BI dashboard showing landing page A/B test results, visitor engagement and the 95% confidence interval](pictures/AB%20Test%20Screenshot.png)

The [Power BI report](powerBI/AB%20Test%20Dashboard.pbix) translates the statistical analysis into business-facing visuals:

- **KPI cards:** bounce rate reduction, relative improvement, margin of error, overall bounce rate and session volumes.
- **Landing page comparison:** original homepage versus new landing page bounce rates.
- **Session outcomes:** a stacked chart of bounced versus non-bounced sessions.
- **Statistical confidence:** a 95% confidence interval visual and zero-change reference line.
- **Business recommendation:** an interpretation of the experiment and suggested next steps.

**Sign convention:** The dashboard displays *variant minus control* (**−5.10 percentage points**), while the notebook describes the *reduction* as *control minus variant* (**+5.10 percentage points**). These show the same improvement in opposite directions.

The included screenshot lets visitors review the dashboard without Power BI Desktop. The `.pbix` file is available for those who want to inspect the report itself.

## Business Objective & Experiment Design

The goal was to identify eligible test sessions, compare the original homepage with `/lander-1`, quantify the change in bounce rate, assess statistical significance, and communicate a measured business recommendation.

| Parameter | Definition |
| --- | --- |
| Control group | Original homepage (`/home`) |
| Variant group | Redesigned landing page (`/lander-1`) |
| Test period | 19 June 2012 – 27 July 2012 |
| Acquisition source | `gsearch` |
| Campaign | `nonbrand` |
| Primary metric | Bounce rate |
| Unit of analysis | Website session |
| Confidence level | 95% |
| Significance level | 5% (\(\alpha = 0.05\)) |
| Control sample | 2,261 sessions |
| Variant sample | 2,316 sessions |

A **bounce** is a session containing exactly one pageview. The original notebook identifies the experiment start from the first `/lander-1` visit (`website_pageview_id = 23504`) on 19 June 2012, with an exclusive cutoff of 28 July 2012.

### Source Data

The Maven Fuzzy Factory dataset contains website visits, pageviews, orders and product information.

| CSV dataset | Rows | Columns | Description |
| --- | ---: | ---: | --- |
| `website_sessions.csv` | 472,871 | 9 | Website sessions, acquisition channels, campaigns and devices |
| `website_pageviews.csv` | 1,188,124 | 4 | Pageviews and page URLs |
| `orders.csv` | 32,313 | 8 | Orders, quantities, revenue and costs |
| `order_items.csv` | 40,025 | 7 | Individual order items |
| `order_item_refunds.csv` | 1,731 | 5 | Refunded order items |
| `products.csv` | 4 | 3 | Product details |

The notebook loads all six source tables and the data dictionary, while its session-level analysis primarily uses **sessions, pageviews and orders**. The Prefect pipeline also uses these three CSVs as inputs.

## Data Preparation & Statistical Analysis

### Notebook Analysis

The original [Jupyter notebook](analysis/Landing%20Page%20AB%20Page.ipynb) documents the exploratory analysis and feature engineering:

1. **Load and validate data:** inspect the CSV files, convert date fields, and check joins and keys.
2. **Create session-level records:** identify the landing page and number of pageviews per session; aggregate order data using `website_session_id`.
3. **Engineer metrics:** derive `bounced`, `converted`, order totals, revenue, costs and time-based fields.
4. **Filter the experiment:** restrict the sample to the selected `gsearch` / `nonbrand` traffic and the specified test window.
5. **Compare groups:** calculate sessions, bounced sessions, bounce rates and a 95% confidence interval for the difference.

Selected session-level features include `landing_page`, `first_pageview_id`, `total_pageviews`, `total_orders`, `total_revenue`, `total_cost`, `total_items`, `converted`, `bounced`, `gross_profit` and date-derived fields. Left joins preserve sessions that did not result in a purchase; `validate="one_to_one"` checks the expected uniqueness of session-level join keys.

Example experiment filter from the notebook:

```python
filtered_sessions = session_data[
    (session_data["date"] < date(2012, 7, 28))
    & (session_data["utm_source"] == "gsearch")
    & (session_data["utm_campaign"] == "nonbrand")
].copy()
```

### Statistical Methodology

The hypotheses are:

- **Null hypothesis (\(H_0\)):** the control and variant bounce rates are equal.
- **Alternative hypothesis (\(H_1\)):** the bounce rates differ.

With \(p_c\) and \(p_v\) representing the observed control and variant bounce rates and \(n_c\) and \(n_v\) their sample sizes:

**Bounce rate**

$$
\hat{p} = \frac{\text{Bounced Sessions}}{\text{Total Sessions}}
$$

**Absolute bounce rate reduction**

$$
\Delta = p_c - p_v
$$

**Relative bounce rate reduction**

$$
\frac{p_c-p_v}{p_c}\times 100\%
$$

**Unpooled standard error of the difference**

$$
SE = \sqrt{\frac{p_c(1-p_c)}{n_c}+\frac{p_v(1-p_v)}{n_v}}
$$

**Two-sided 95% confidence interval**

$$
CI_{95\%} = \Delta \pm z_{1-\alpha/2}SE
$$

For \(\alpha=0.05\), \(z_{1-\alpha/2}\approx1.96\). The notebook obtained the critical value with `scipy.stats.norm.ppf`.

| Statistical measure | Result |
| --- | ---: |
| Estimated reduction | +5.10 percentage points |
| Relative reduction | 8.74% |
| Critical Z-value | 1.9600 |
| Standard error | Approximately 0.01466 |
| Margin of error | ±2.87 percentage points |
| 95% CI lower limit | +2.22 percentage points |
| 95% CI upper limit | +7.97 percentage points |

The confidence limits use unrounded proportions before final display rounding.

### Landing Page Performance

| Metric | Control (`/home`) | Variant (`/lander-1`) |
| --- | ---: | ---: |
| Sessions | 2,261 | 2,316 |
| Bounced sessions | 1,319 | 1,233 |
| Non-bounced sessions | 942 | 1,083 |
| Bounce rate | 58.34% | **53.24%** |
| Non-bounce rate | 41.66% | **46.76%** |

## Reusable Data Pipeline with Prefect

To turn the exploratory analysis into reusable software, I extracted transformations into testable Python modules and implemented a [Prefect flow](pipeline-api/pipeline.py).

The pipeline performs these tasks in sequence:

1. **Extract:** read `website_sessions.csv`, `website_pageviews.csv` and `orders.csv` from `pipeline-api/data/raw/`.
2. **Validate:** check required columns and unique/non-null primary keys.
3. **Transform:** construct session-level facts, determine the first page of each full session, and flag bounces and conversions.
4. **Aggregate:** calculate per-page metrics, the estimated reduction and its normal-approximation 95% confidence interval.
5. **Export:** save the processed data for downstream analysis and the API.

Prefect provides task states, logs and orchestration. The extraction task includes a retry policy. A local served deployment can optionally run on a daily schedule; the historical input CSVs do not update automatically.

### Pipeline Outputs

| Generated file | Contents |
| --- | --- |
| `data/processed/ab_session_facts.csv` | One record per eligible experiment session, including landing page, pageviews, bounce and conversion flags |
| `data/processed/ab_landing_page_summary.csv` | Sessions, bounced sessions, conversions, bounce rate and conversion rate by page |
| `data/processed/ab_effect_estimate.csv` | Absolute and relative bounce rate reduction and 95% confidence limits |

The pipeline computes the same *type* of business metrics as the notebook, but uses an improved experiment boundary: it determines eligibility using the full session start and retains complete pageview histories. Outputs should therefore be reconciled against the original notebook before asserting exact equality.

### Run the Pipeline (PowerShell)

From the repository root:

```powershell
cd pipeline-api
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt -r requirements-week2.txt -r requirements-week3.txt
```

Place the original Maven `website_sessions.csv`, `website_pageviews.csv` and `orders.csv` files in `data/raw/`, then run:

```powershell
python pipeline.py
```

To inspect Prefect runs locally, start `prefect server start` in one terminal. In another terminal in `pipeline-api/`, run:

```powershell
prefect config set PREFECT_API_URL="http://127.0.0.1:4200/api"
python pipeline.py
```

Prefect UI: http://127.0.0.1:4200. The optional `python pipeline.py --serve` command creates a daily 09:00 served deployment **while the Prefect server and serving process are running**.

## FastAPI: Exposing the A/B Test Results

The [FastAPI service](pipeline-api/app/main.py) reads the pipeline-generated `data/processed/ab_effect_estimate.csv` file and validates the response model with Pydantic. Applications can retrieve the saved results without rerunning the pipeline for each request.

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Simple health check returning `{"status": "ok"}` |
| `GET /metrics` | Returns experiment details, bounce reduction, relative reduction and confidence limits |
| `GET /experiments` | Lists the currently represented Home vs `/lander-1` experiment |
| `GET /docs` | Interactive Swagger UI documentation |
| `GET /openapi.json` | Machine-readable OpenAPI specification |
| `POST /ask` | **Not implemented**: validates a question but returns HTTP 501 pending a future LLM integration |

After generating the pipeline outputs, start the API from `pipeline-api/`:

```powershell
python -m uvicorn app.main:app --reload
```

Open [http://localhost:8000/docs](http://localhost:8000/docs) to test the endpoints. The metrics file location can be overridden with the `AB_TEST_METRICS_PATH` environment variable.

## Docker: Containerising the API

The [Dockerfile](pipeline-api/Dockerfile) packages the FastAPI application and its dependencies into a Python 3.11 image. It also copies a generated metrics CSV into the image, so **run the pipeline first** to ensure that file exists.

From the `pipeline-api/` directory:

```powershell
docker build -t ecommerce-ab-api .
```

Run the API in a container and mount local processed data as read-only:

```powershell
docker run -d --name ab-api -p 8000:8000 --mount "type=bind,source=$(Resolve-Path .\data\processed),target=/app/data/processed,readonly" ecommerce-ab-api
```

The API documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs). Useful commands:

```powershell
docker ps
docker logs ab-api
docker stop ab-api
docker rm ab-api
```

## Automated Testing & CI/CD

### Pytest and Ruff

The engineering code uses **Pytest** for automated testing and **Ruff** for linting and formatting. Run these from `pipeline-api/`:

```powershell
python -m pytest -q
python -m ruff check app tests ab_test.py pipeline.py transforms.py
python -m ruff format --check app tests ab_test.py pipeline.py transforms.py
```

For local fixes:

```powershell
python -m ruff check app tests ab_test.py pipeline.py transforms.py --fix
python -m ruff format app tests ab_test.py pipeline.py transforms.py
```

The tests cover transformation rules, statistical calculations and API behaviour, including error handling. The original notebook is retained as a separate analysis artifact.

### GitHub Actions Workflow

The [GitHub Actions workflow](.github/workflows/ci.yml) is configured to run on pushes to `main`, pull requests targeting `main`, and manual dispatch. It:

1. Checks out the repository and installs dependencies using Python 3.11.
2. Runs Ruff lint and formatting checks.
3. Runs the Pytest suite.
4. Builds the Docker image after the quality job succeeds.
5. **Publishes the image to GitHub Container Registry (GHCR) on pushes to `main`**. Pull requests build but do not publish the image.

The CI badge at the top of the README displays the workflow status. Publishing an image is **not the same as deploying the API to a running cloud service**.

## Business Recommendation

Consider adopting `/lander-1` for eligible nonbrand paid search traffic, subject to confirming the validity of the experiment and ensuring that downstream commercial performance is not adversely affected.

Before a wider rollout, compare purchase conversion, revenue per session and conversion-funnel progression to determine whether the engagement improvement creates business value.

## Limitations & Future Work

- **Experiment validity:** Random assignment and allocation balance were not independently verified; causal conclusions depend on the test design and assumptions.
- **Session dependence:** Repeat sessions from the same visitor may violate the independence assumption of the confidence interval.
- **Notebook boundary:** The original notebook filters pageviews by ID before constructing the final session summary, potentially truncating sessions that cross the experiment start. The pipeline instead uses full-session histories; compare the outputs before treating them as exactly identical.
- **Historical scope:** Results apply to the selected 2012 `gsearch` / `nonbrand` experiment, not necessarily to all traffic or present-day behaviour.
- **Commercial outcomes:** Bounce-rate reduction does not establish an improvement in conversion, revenue or gross profit.
- **Integration:** The Power BI dashboard and pipeline are related portfolio components, but an automatic Power BI refresh from the pipeline has not been implemented.
- **Future enhancements:** Add allocation-balance and device-segment checks, examine revenue and conversion impacts, automate report refresh where appropriate, and deploy the API to a managed hosting service if required.

## Reproduce or Explore the Project

- **View the analytics:** Open the [analysis notebook](analysis/Landing%20Page%20AB%20Page.ipynb) and update its `data_path` to the downloaded Maven CSVs; install `pandas`, `numpy`, `scipy` and `jupyter` as needed.
- **Explore the dashboard:** View the screenshot above or open the [Power BI report](powerBI/AB%20Test%20Dashboard.pbix) in Power BI Desktop.
- **Run the pipeline:** Follow the PowerShell commands in the Prefect section to create the three processed CSVs.
- **Use the API:** Start FastAPI locally or in Docker and visit `/docs`.
- **Review engineering details:** Inspect the [pipeline and API folder](pipeline-api/) and [CI/CD workflow](.github/workflows/ci.yml).

## Technologies & Skills Demonstrated

| Area | Technologies and techniques |
| --- | --- |
| Statistical analysis | Python, Pandas, NumPy, SciPy, two-proportion confidence interval |
| Business intelligence | Power BI, KPI visualisation, experiment reporting |
| Software engineering | Modular Python, typed API models, input validation, automated testing |
| Data engineering | ETL, session-level transformations, Prefect orchestration, CSV outputs |
| API development | FastAPI, Pydantic, REST endpoints, OpenAPI |
| Containerisation | Docker, bind mounts, reproducible runtime |
| Continuous integration and delivery | GitHub Actions, Ruff, Pytest, Docker build and GHCR publishing |

## Acknowledgements

The business scenario and source data come from the [Maven Analytics Landing Page A/B Test guided project](https://app.mavenanalytics.io/guided-projects/8c4fe9d3-e71c-4333-82a6-0c06ff1557a1#projectBrief). The Python analysis, statistical interpretation, Power BI dashboard and software engineering extensions are presented as my portfolio implementation of that guided case.
