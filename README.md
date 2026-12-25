
# Zippto Night Owl – Late-Night Delivery Profitability Analysis

### India AI Open | Round 2 | Data Analyst (Build)

**Developed by:** Siripuram Laharika

## Project Overview

Zippto is a 10-minute grocery delivery platform that introduced midnight-to-4 AM delivery across four Indian cities. This project evaluates whether late-night delivery is financially sustainable and whether free delivery improves customer behaviour and business profitability.

## Business Objectives

- Identify and resolve data quality issues.
- Analyse day and night order profitability.
- Evaluate city-wise contribution margins.
- Answer the 12 mandatory business questions.
- Measure the impact of free delivery using A/B testing.
- Identify novelty effects and break-even opportunities.
- Provide actionable business recommendations.
- Develop an interactive Power BI dashboard.

## Tools and Technologies

| Technology | Purpose |
|---|---|
| Python | Data processing and analytics |
| Pandas | Data cleaning and transformation |
| NumPy | Numerical calculations |
| SciPy | Statistical hypothesis testing |
| Matplotlib | Data visualisation |
| Jupyter Notebook | Reproducible analysis |
| VS Code | Development environment |
| Power BI | Interactive dashboard |
| DAX | Dashboard measures |
| GitHub | Project documentation and version control |

## Dataset Overview

- Raw order records: 340,249
- Cleaned delivered orders: 316,981
- Analysis duration: 16 weeks
- Post-launch analysis: 8 weeks
- Cities: Bengaluru, Mumbai, Hyderabad and Gurugram
- Experiment participants: 42,000
- Night delivery window: 00:00–04:00 IST
- Launch date: 28 September 2026

## Project Workflow

1. Data Understanding
2. Data Quality Assessment
3. Data Cleaning and Transformation
4. Exploratory Data Analysis
5. Unit Economics Analysis
6. Business Question Analysis
7. A/B Experiment Evaluation
8. Statistical Significance Testing
9. Weekly Novelty Effect Analysis
10. Power BI Dashboard Development
11. Business Recommendations and CFO Memo

## Key Business Findings

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Post-launch total orders | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution per order | -₹21.52 |
| Day contribution per order | ₹97.17 |
| Night repeat rate | 85.72% |
| Total night contribution | -₹631,513.43 |
| Free-delivery frequency lift | 14.85% |
| Duplicate rows removed | 3,702 |

## A/B Experiment Results

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.6501 | 0.7467 |
| Conversion rate | 21.1750% | 21.5281% |
| Contribution margin per order | -₹8.31 | -₹32.91 |

Free delivery significantly increased order frequency but did not produce a statistically significant conversion improvement. It also reduced contribution margin and generated an estimated incremental variable contribution loss of ₹263,247.90.

## Power BI Dashboard

The dashboard consists of four analytical pages:

1. Executive Overview
2. Unit Economics and Profitability
3. A/B Experiment Analysis
4. Business Recommendations and Break-Even Opportunities

[View Dashboard PDF](Zippto_Night_Owl_Dashboard_final.pdf)

Live interactive dashboard: Link to be added after publication.

## Project Notebooks

| Notebook | Description |
|---|---|
| [01 Data Understanding](01_data_understanding.ipynb) | Data exploration, cleaning and validation |
| [02 Unit Economics](02_unit_economics.ipynb) | Revenue, operating costs, profitability and break-even analysis |
| [03 Business Questions](03_business_questions.ipynb) | Answers and queries for all 12 business questions |
| [04 Experiment Readout](04_experiment_readout.ipynb) | A/B testing, confidence intervals and novelty analysis |

## Project Reports

- [Final Business Analysis Report (PDF)](Zippto_Night_Owl_Final_Business_Analysis_Report.pdf)
- [Editable Business Analysis Report (Word)](Zippto_Night_Owl_Final_Business_Analysis_Report.docx)
- [12 Business Questions and Answers](business_answers.csv)
- [Data Cleaning Summary](cleaning_summary.csv)
- [Unit Economics Summary](unit_economics_summary.csv)
- [Experiment KPI Scorecard](experiment_kpi_scorecard.csv)

## Business Recommendations

- Avoid scaling unrestricted free delivery.
- Introduce minimum basket value requirements for fee waivers.
- Test targeted customer incentives.
- Optimise night store and rider operating costs.
- Prioritise Bengaluru for profitability improvement.
- Investigate Hyderabad's negative contribution margin.
- Monitor customer retention and refund rates.
- Conduct a profitability-focused follow-up experiment.

## Reproducibility

Obtain the original Zippto Night Owl v1.1 competition dataset.

Open the notebooks in VS Code or Jupyter Notebook, install the required Python packages, configure the dataset paths and execute the notebooks sequentially from 01 to 04.

Raw customer-level data is not included in this public repository.

## Limitations

- The experiment covers only eight post-launch weeks.
- Long-term customer retention is not established.
- Pre-launch covariate balance requires further verification.
- AOV significance testing was not included in the saved experiment results.
- Break-even estimates assume unchanged variable contribution and operating costs.

## Responsible Use of AI

AI was used to assist with code development, debugging, statistical interpretation and documentation. Analytical outputs were checked against saved notebook calculations, exported CSV results and dashboard metrics.

## Conclusion

Late-night delivery demonstrates meaningful customer demand but remains contribution-margin negative. Free delivery increases order frequency without delivering sustainable incremental profitability.

Zippto should continue controlled night operations while improving unit economics rather than expanding unrestricted delivery subsidies.

## Author

**Siripuram Laharika**

B.Tech – Computer Science and Engineering (Data Science)

GitHub: [Laharika-04](https://github.com/Laharika-04)

## Live Interactive Dashboard

[View Zippto Night Owl Dashboard](https://zippto-night-owl-analysis-xeeikbr87e5gvkfznyxd7l.streamlit.app/)

The interactive dashboard is publicly deployed using Streamlit Community Cloud and includes executive analytics, unit economics, A/B experiment analysis and business recommendations.




