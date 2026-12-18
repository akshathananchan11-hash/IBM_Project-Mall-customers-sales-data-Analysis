# 🛍️ Mall Customers Sales Data Analysis

> **Exploratory Data Analysis & Customer Segmentation** using Python and K-Means Clustering, presented as a fully self-contained interactive HTML report.

---

## 📋 Project Info

| Field | Details |
|---|---|
| **Student** | Akshatha N Anchan |
| **Roll No** | 26250108 |
| **Branch** | MCA |
| **Year** | 2026 |
| **College** | St Aloysius (Deemed to be University) |
| **Date** | 19/12/2026 |

---

## 📌 Project Overview

This project performs a full end-to-end data analysis on a mall customer dataset sourced from Kaggle. The goal is to understand customer demographics, spending behaviour, and to segment customers into meaningful groups using unsupervised machine learning (K-Means Clustering).

The final output is a **single self-contained HTML report** (`Mall_Customers_Report.html`) with an interactive multi-chapter layout — no server or internet connection needed to view it.

---

## 📂 Repository Structure

```
Mall Project/
│
├── Mall_Customers.csv              # Raw dataset (200 records, 5 columns)
│
├── check_data.py                   # Step 1 – Data quality audit script
├── analysis.py                     # Step 2 – Full EDA + KMeans + chart generation
├── gen_distribution_charts.py      # Step 3 – Distribution chart generation
├── gen_correlation_charts.py       # Step 4 – Correlation chart generation
├── build_report.py                 # Step 5 – Assembles all charts into HTML report
│
├── Mall_Customers_Report.html      # 📊 Final self-contained interactive report
│
└── output/                         # Generated charts and JSON stats
    ├── stats.json
    ├── dist_stats.json
    ├── corr_stats.json
    ├── charts_b64.json             # All charts encoded as base64 (used by report builder)
    └── *.png                       # Individual chart images
```

---

## 📊 Dataset

| Attribute | Details |
|---|---|
| **Source** | [Kaggle – Customer Segmentation Tutorial](https://www.kaggle.com/datasets/vjchoudhary7/customer-segmentation-tutorial-in-python) |
| **Records** | 200 customers |
| **Columns** | 5 |
| **Missing Values** | 0 |
| **Duplicates** | 0 |

### Columns

| Column | Type | Description |
|---|---|---|
| `CustomerID` | Integer | Unique customer identifier (1–200) |
| `Gender` | Categorical | Male / Female |
| `Age` | Integer | Customer age (18–70) |
| `Annual Income (k$)` | Integer | Annual income in thousands of USD (15–137) |
| `Spending Score` | Integer | Mall-assigned score based on behaviour (1–100) |

---

## 🔑 Key Performance Indicators

| KPI | Value |
|---|---|
| Total Customers | 200 |
| Female Shoppers | 56% |
| Male Shoppers | 44% |
| Average Age | 38.85 years |
| Average Annual Income | $60.56k |
| Median Annual Income | $61.5k |
| Average Spending Score | 50.20 / 100 |
| Age–Score Correlation | r = −0.33 (weak negative) |
| Income–Score Correlation | r = 0.01 (no correlation) |
| K-Means Clusters (k) | 5 |

---

## 🔍 Analysis Chapters

The HTML report walks through **10 chapters**:

1. **Overview** – Project summary, dataset preview, and raw data table
2. **Data Quality** – Missing value check, duplicate detection, outlier analysis
3. **Descriptive Statistics** – Mean, median, std dev, quartiles for all numeric columns
4. **Gender Distribution** – Pie chart and grouped bar comparisons
5. **Age Distribution** – Histogram and age-group bar chart
6. **Income Distribution** – Histogram with mean/median markers
7. **Spending Score Distribution** – Histogram and box-plot by age group
8. **Correlation Analysis** – Heatmap, scatter matrix, and pairwise correlation charts
9. **Income vs Spending Score** – Scatter plot coloured by gender
10. **Customer Segmentation** – K-Means elbow curve, cluster scatter plot, and segment profiles

---

## 🤖 Machine Learning – K-Means Clustering

- **Features used:** Annual Income, Spending Score (standardised with `StandardScaler`)
- **Optimal k:** 5 (determined using the Elbow Method)
- **Library:** `scikit-learn`

### Customer Segments

| Segment | Avg Age | Avg Income | Avg Score | Profile |
|---|---|---|---|---|
| Cluster A | 42.7 | $55.3k | 49.5 | Average All-Round |
| **Cluster B** ⭐ | 32.7 | $86.5k | 82.1 | **High Income, High Spender** |
| Cluster C | 25.3 | $25.7k | 79.4 | Low Income, High Spender |
| Cluster D | 41.1 | $88.2k | 17.1 | High Income, Low Spender |
| Cluster E | 45.2 | $26.3k | 20.9 | Low Income, Low Spender |

> **Cluster B** is the premium target — young, high-earning, and already spending enthusiastically.  
> **Cluster D** is the hidden opportunity — wealthy shoppers who currently under-spend.

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3 | Core scripting |
| pandas | Data loading, cleaning, manipulation |
| NumPy | Numerical computations |
| matplotlib | Chart generation |
| scikit-learn | K-Means clustering, StandardScaler |
| JSON | Intermediate data storage |
| HTML / CSS / JS | Self-contained interactive report |

---

## 🚀 How to Run

### Prerequisites

```bash
pip install pandas numpy matplotlib scikit-learn
```

### Steps

```bash
# 1. Audit the data quality
python check_data.py

# 2. Run the full EDA + clustering + chart generation
python analysis.py

# 3. Generate distribution charts
python gen_distribution_charts.py

# 4. Generate correlation charts
python gen_correlation_charts.py

# 5. Build the final HTML report
python build_report.py
```

Then open **`Mall_Customers_Report.html`** in any modern browser — no internet connection required.

---

## 📈 Key Insights

- **Income does not predict spending** (r ≈ 0.01) — segment-based strategies outperform income-tier targeting.
- **Younger customers spend more** (Age vs Score r = −0.33) — the 20–29 age cohort has the highest average spending score.
- **Female customers** are the majority (56%) and have a slightly higher average spending score than males.
- **5 distinct customer personas** exist in the data, each requiring a tailored marketing approach.

---

## 📄 License

This project is submitted as an academic assignment. The dataset is publicly available on [Kaggle](https://www.kaggle.com/datasets/vjchoudhary7/customer-segmentation-tutorial-in-python) under its original license.
