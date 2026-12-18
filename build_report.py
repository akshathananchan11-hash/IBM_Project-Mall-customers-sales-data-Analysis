"""Build the 3-panel self-contained HTML report."""
import json, os

with open("output/charts_b64.json") as f:
    charts = json.load(f)

def img(key):
    return "data:image/png;base64," + charts[key]

# ── Sections: (id, nav-label, story-step, h2-title, sub-title, body-html) ────
# Body-html uses {img_X} placeholders replaced below.

# ── Inline first 10 rows of raw data (shown first 7, rest scroll) ────────────
RAW_ROWS = [
    [1,"Male",19,15,39],[2,"Male",21,15,81],[3,"Female",20,16,6],
    [4,"Female",23,16,77],[5,"Female",31,17,40],[6,"Female",22,17,76],
    [7,"Female",35,18,6],[8,"Female",23,18,94],[9,"Male",64,19,3],
    [10,"Female",30,19,72],[11,"Male",67,19,14],[12,"Female",35,19,99],
    [13,"Female",58,20,15],[14,"Female",24,20,77],[15,"Male",37,20,13],
]

ROW_HEIGHT = 38   # px per body row — must match CSS

def build_data_table():
    # Header: separate table so it stays fixed while tbody scrolls
    thead_html = """<table class="data-table dt-head">
  <colgroup>
    <col style="width:16%"><col style="width:16%">
    <col style="width:16%"><col style="width:28%"><col style="width:24%">
  </colgroup>
  <thead><tr>
    <th class="col-id">CustomerID<span class="col-tag tag-id">ID</span></th>
    <th class="col-cat">Gender<span class="col-tag tag-cat">CAT</span></th>
    <th class="col-num">Age<span class="col-tag tag-num">NUM</span></th>
    <th class="col-num">Annual Income (k$)<span class="col-tag tag-num">NUM</span></th>
    <th class="col-num">Spending Score<span class="col-tag tag-num">NUM</span></th>
  </tr></thead>
</table>"""

    rows = ""
    for r in RAW_ROWS:
        cid, gender, age, income, score = r
        g_cls = "val-female" if gender == "Female" else "val-male"
        rows += f"""<tr>
    <td class="col-id">{cid}</td>
    <td class="col-cat"><span class="{g_cls}">{gender}</span></td>
    <td class="col-num">{age}</td>
    <td class="col-num">{income}</td>
    <td class="col-num">{score}</td>
  </tr>"""

    tbody_html = f"""<div class="dt-scroll">
  <table class="data-table dt-body">
    <colgroup>
      <col style="width:16%"><col style="width:16%">
      <col style="width:16%"><col style="width:28%"><col style="width:24%">
    </colgroup>
    <tbody>{rows}</tbody>
  </table>
</div>"""

    return thead_html + tbody_html

sections = [
    # ── ABOUT DATA ────────────────────────────────────────────────────────────
    ("sec-overview", "About Data", "Chapter 1 of 7 · Setting the Scene",
     "About the Data",
     "Mall_Customers.csv · sourced from a shopping mall customer database",
     f"""
<!-- dataset description -->
<div class="about-desc">
  <p>This dataset captures <strong>200 mall shoppers</strong> across five attributes: a unique identifier, demographic information (gender and age), economic standing (annual income), and behavioural data (spending score assigned by the mall based on customer behaviour and purchase patterns).</p>
  <p style="margin-top:8px">The data is <strong>complete with no missing values</strong>, making it ideal for exploratory analysis and customer segmentation without any imputation step.</p>
</div>

<!-- colour-coded legend -->
<div class="col-legend">
  <span class="leg-item"><span class="leg-dot dot-id"></span>Unique ID</span>
  <span class="leg-item"><span class="leg-dot dot-cat"></span>Categorical</span>
  <span class="leg-item"><span class="leg-dot dot-num"></span>Numerical</span>
  <span class="leg-item"><span class="leg-dot dot-female"></span>Female</span>
  <span class="leg-item"><span class="leg-dot dot-male"></span>Male</span>
</div>

<!-- data table: 7 rows fixed height, rest scroll -->
<div class="data-table-wrap">
  {build_data_table()}
</div>
<p class="table-note">Showing first 15 rows &nbsp;·&nbsp; 7 rows visible &nbsp;·&nbsp; scroll ↕ for more &nbsp;|&nbsp; 200 total records</p>

<!-- column descriptions -->
<div class="col-desc-grid">
  <div class="col-desc-card id-card">
    <div class="col-desc-head"><span class="col-tag tag-id">ID</span> CustomerID</div>
    <div class="col-desc-body">A unique integer identifier assigned to each customer. Used purely for record tracking — not used in any analysis.</div>
  </div>
  <div class="col-desc-card cat-card">
    <div class="col-desc-head"><span class="col-tag tag-cat">CAT</span> Gender</div>
    <div class="col-desc-body">Binary categorical variable — <em>Male</em> or <em>Female</em>. Used to compare spending and income patterns across genders.</div>
  </div>
  <div class="col-desc-card num-card">
    <div class="col-desc-head"><span class="col-tag tag-num">NUM</span> Age</div>
    <div class="col-desc-body">Customer age in years (18 – 70). Key predictor of spending behaviour: younger customers tend to have higher spending scores.</div>
  </div>
  <div class="col-desc-card num-card">
    <div class="col-desc-head"><span class="col-tag tag-num">NUM</span> Annual Income (k$)</div>
    <div class="col-desc-body">Self-reported annual income in thousands of USD ($15 k – $137 k). Used to identify high-value customer segments.</div>
  </div>
  <div class="col-desc-card num-card">
    <div class="col-desc-head"><span class="col-tag tag-num">NUM</span> Spending Score</div>
    <div class="col-desc-body">Mall-assigned score from 1 to 100 based on purchase frequency and amount. The primary target variable for segmentation.</div>
  </div>
</div>

<p class="story">Five columns, 200 rows, zero missing values — a rare, clean dataset. The <strong>Spending Score</strong> is the analytical centrepiece: it quantifies how actively each customer shops, making it the perfect lens for segmentation.</p>
"""),

    # ── DATA CLEANING ─────────────────────────────────────────────────────────
    ("sec-cleaning", "Data Cleaning", "Chapter 2 of 8 · Data Quality",
     "Data Cleaning & Quality Audit",
     "Full audit run in Python — pandas · numpy · IQR method",
     """
<!-- overall verdict banner -->
<div class="verdict-banner verdict-clean">
  <span class="verdict-icon">&#10003;</span>
  <div>
    <div class="verdict-title">Dataset is clean — no data removed</div>
    <div class="verdict-sub">All 200 rows and 5 columns passed every quality check. The dataset is ready for analysis as-is.</div>
  </div>
</div>

<!-- checks grid -->
<div class="checks-grid">

  <div class="check-card pass">
    <div class="check-header">
      <span class="check-icon pass-icon">&#10003;</span>
      <span class="check-label">Missing Values</span>
      <span class="check-badge badge-pass">PASS</span>
    </div>
    <div class="check-body">
      <div class="ba-row">
        <div class="ba-box before"><div class="ba-lbl">Before</div><div class="ba-val">0 missing cells</div><div class="ba-sub">across all 5 columns</div></div>
        <div class="ba-arrow">&#8594;</div>
        <div class="ba-box after"><div class="ba-lbl">After</div><div class="ba-val">0 missing cells</div><div class="ba-sub">no imputation needed</div></div>
      </div>
      <p class="check-desc">Checked with <code>df.isnull().sum()</code>. Every field in every row is populated — no imputation or row removal was required.</p>
    </div>
  </div>

  <div class="check-card pass">
    <div class="check-header">
      <span class="check-icon pass-icon">&#10003;</span>
      <span class="check-label">Duplicate Rows</span>
      <span class="check-badge badge-pass">PASS</span>
    </div>
    <div class="check-body">
      <div class="ba-row">
        <div class="ba-box before"><div class="ba-lbl">Before</div><div class="ba-val">0 duplicates</div><div class="ba-sub">exact row matches</div></div>
        <div class="ba-arrow">&#8594;</div>
        <div class="ba-box after"><div class="ba-lbl">After</div><div class="ba-val">0 duplicates</div><div class="ba-sub">no rows dropped</div></div>
      </div>
      <p class="check-desc">Checked with <code>df.duplicated().sum()</code>. No two rows are identical. CustomerID is also fully unique (1 – 200, sequential, no gaps).</p>
    </div>
  </div>

  <div class="check-card pass">
    <div class="check-header">
      <span class="check-icon pass-icon">&#10003;</span>
      <span class="check-label">Categorical Consistency (Gender)</span>
      <span class="check-badge badge-pass">PASS</span>
    </div>
    <div class="check-body">
      <div class="ba-row">
        <div class="ba-box before"><div class="ba-lbl">Before</div><div class="ba-val">2 unique values</div><div class="ba-sub">"Male", "Female"</div></div>
        <div class="ba-arrow">&#8594;</div>
        <div class="ba-box after"><div class="ba-lbl">After</div><div class="ba-val">2 unique values</div><div class="ba-sub">no typos or casing issues</div></div>
      </div>
      <p class="check-desc">Checked with <code>df['Gender'].str.strip().str.lower().unique()</code>. No trailing spaces, mixed case, or unexpected labels found.</p>
    </div>
  </div>

  <div class="check-card pass">
    <div class="check-header">
      <span class="check-icon pass-icon">&#10003;</span>
      <span class="check-label">Domain Validity</span>
      <span class="check-badge badge-pass">PASS</span>
    </div>
    <div class="check-body">
      <div class="ba-row">
        <div class="ba-box before"><div class="ba-lbl">Before</div><div class="ba-val">0 invalid values</div><div class="ba-sub">all within domain</div></div>
        <div class="ba-arrow">&#8594;</div>
        <div class="ba-box after"><div class="ba-lbl">After</div><div class="ba-val">0 invalid values</div><div class="ba-sub">no correction needed</div></div>
      </div>
      <p class="check-desc">Age (18–70), Income (&gt;0), Score (1–99) — all values fall within their expected domains. No impossible ages, negative incomes, or out-of-range scores.</p>
    </div>
  </div>

  <div class="check-card info">
    <div class="check-header">
      <span class="check-icon info-icon">&#8505;</span>
      <span class="check-label">Outlier Review (IQR &times; 1.5)</span>
      <span class="check-badge badge-info">NOTED</span>
    </div>
    <div class="check-body">
      <div class="ba-row">
        <div class="ba-box before"><div class="ba-lbl">Detected</div><div class="ba-val">2 boundary rows</div><div class="ba-sub">Income = $137 k</div></div>
        <div class="ba-arrow">&#8594;</div>
        <div class="ba-box after-keep"><div class="ba-lbl">Decision</div><div class="ba-val">Kept as-is</div><div class="ba-sub">legitimate values</div></div>
      </div>
      <p class="check-desc">The IQR fence for Income is [$–13.2 k, $132.8 k]. Two records with Income = $137 k sit just above the upper fence. These are plausible salaries — not data entry errors — and have been retained to preserve real purchasing-power diversity in the segments.</p>
    </div>
  </div>

  <div class="check-card pass">
    <div class="check-header">
      <span class="check-icon pass-icon">&#10003;</span>
      <span class="check-label">Data Types</span>
      <span class="check-badge badge-pass">PASS</span>
    </div>
    <div class="check-body">
      <div class="ba-row">
        <div class="ba-box before"><div class="ba-lbl">Before</div><div class="ba-val">Correct types</div><div class="ba-sub">int64 / str</div></div>
        <div class="ba-arrow">&#8594;</div>
        <div class="ba-box after"><div class="ba-lbl">After</div><div class="ba-val">No casting needed</div><div class="ba-sub">all columns valid</div></div>
      </div>
      <p class="check-desc">CustomerID, Age, Income, Score are <code>int64</code>; Gender is <code>str</code>. No type coercion or casting was required before analysis.</p>
    </div>
  </div>

</div>

<!-- summary table -->
<h3 class="sum-head">Cleaning Summary</h3>
<table class="clean-summary-table">
  <thead><tr><th>Check</th><th>Tool / Method</th><th>Issues Found</th><th>Action Taken</th><th>Result</th></tr></thead>
  <tbody>
    <tr><td>Missing values</td><td><code>df.isnull().sum()</code></td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Duplicate rows</td><td><code>df.duplicated()</code></td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>ID uniqueness</td><td><code>df['CustomerID'].duplicated()</code></td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Gender typos / casing</td><td><code>str.strip().str.lower()</code></td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Age domain (18–120)</td><td>Range check</td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Income domain (&gt;0)</td><td>Range check</td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Score domain (1–100)</td><td>Range check</td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Outliers — Age</td><td>IQR &times; 1.5 fence</td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Outliers — Income</td><td>IQR &times; 1.5 fence</td><td>2 (Income = $137 k)</td><td>Retained — legitimate</td><td><span class="badge-info-sm">&#8505; Noted</span></td></tr>
    <tr><td>Outliers — Score</td><td>IQR &times; 1.5 fence</td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
    <tr><td>Data types</td><td><code>df.dtypes</code></td><td>0</td><td>None</td><td><span class="badge-pass-sm">&#10003; Passed</span></td></tr>
  </tbody>
</table>

<p class="story"><strong>Dataset verdict: production-ready.</strong> Out of 11 quality checks run, 10 passed cleanly and 1 was noted (2 high-income records at the IQR boundary — retained as valid). The analysis uses all 200 original records with no rows removed, imputed, or modified.</p>
"""),

    # ── DATA DISTRIBUTION ─────────────────────────────────────────────────────
    ("sec-dist-col", "Data Distribution", "Chapter 3 of 9 · How Data Is Spread",
     "Data Distribution",
     "Per-column histograms &amp; box plots — Python: matplotlib · scipy.stats",
     """
<!-- intro strip -->
<div class="dist-intro">
  How are values distributed across each column? Histograms reveal the <strong>shape</strong> of the data; box plots reveal the <strong>spread, median, and outliers</strong>. Together they answer: is this column uniform, skewed, or clustered?
</div>

<!-- ── AGE ───────────────────────────────────────────────────────── -->
<div class="dist-col-block">
  <div class="dist-col-header age-header">
    <span class="dist-col-name">&#128100; Age</span>
    <span class="dist-pill">Numerical &nbsp;·&nbsp; Right-skewed</span>
    <span class="dist-pill">Skew: +0.486</span>
    <span class="dist-pill">Kurtosis: &minus;0.672</span>
    <span class="dist-pill">0 outliers</span>
  </div>
  <div class="dist-chart-wrap">
    <img src="{dist_age}" alt="Age distribution">
  </div>
  <div class="dist-stats-row">
    <div class="dstat"><div class="dstat-lbl">Min</div><div class="dstat-val age-txt">18</div></div>
    <div class="dstat"><div class="dstat-lbl">Q1</div><div class="dstat-val age-txt">28.75</div></div>
    <div class="dstat"><div class="dstat-lbl">Median</div><div class="dstat-val age-txt">36.0</div></div>
    <div class="dstat"><div class="dstat-lbl">Mean</div><div class="dstat-val age-txt">38.85</div></div>
    <div class="dstat"><div class="dstat-lbl">Q3</div><div class="dstat-val age-txt">49.0</div></div>
    <div class="dstat"><div class="dstat-lbl">Max</div><div class="dstat-val age-txt">70</div></div>
    <div class="dstat"><div class="dstat-lbl">IQR</div><div class="dstat-val age-txt">20.25</div></div>
    <div class="dstat"><div class="dstat-lbl">Std Dev</div><div class="dstat-val age-txt">13.97</div></div>
  </div>
  <p class="dist-insight">Most customers fall in the <strong>26–50 range</strong>. The slight right skew (mean > median) means a tail of older shoppers pulls the average up. No statistical outliers — the age range is entirely plausible for mall shoppers.</p>
</div>

<!-- ── ANNUAL INCOME ─────────────────────────────────────────────── -->
<div class="dist-col-block">
  <div class="dist-col-header income-header">
    <span class="dist-col-name">&#128176; Annual Income (k$)</span>
    <span class="dist-pill">Numerical &nbsp;·&nbsp; Right-skewed</span>
    <span class="dist-pill">Skew: +0.322</span>
    <span class="dist-pill">Kurtosis: &minus;0.098</span>
    <span class="dist-pill warn-pill">2 IQR outliers (noted)</span>
  </div>
  <div class="dist-chart-wrap">
    <img src="{dist_income}" alt="Income distribution">
  </div>
  <div class="dist-stats-row">
    <div class="dstat"><div class="dstat-lbl">Min</div><div class="dstat-val income-txt">15</div></div>
    <div class="dstat"><div class="dstat-lbl">Q1</div><div class="dstat-val income-txt">41.5</div></div>
    <div class="dstat"><div class="dstat-lbl">Median</div><div class="dstat-val income-txt">61.5</div></div>
    <div class="dstat"><div class="dstat-lbl">Mean</div><div class="dstat-val income-txt">60.56</div></div>
    <div class="dstat"><div class="dstat-lbl">Q3</div><div class="dstat-val income-txt">78.0</div></div>
    <div class="dstat"><div class="dstat-lbl">Max</div><div class="dstat-val income-txt">137</div></div>
    <div class="dstat"><div class="dstat-lbl">IQR</div><div class="dstat-val income-txt">36.5</div></div>
    <div class="dstat"><div class="dstat-lbl">Std Dev</div><div class="dstat-val income-txt">26.26</div></div>
  </div>
  <p class="dist-insight">Income is broadly spread from $15 k to $137 k with a mild right skew. Near-zero kurtosis means it is close to a <strong>normal (bell) distribution</strong>. The 2 IQR-flagged records ($137 k) are legitimate high earners — the box plot whisker sits just below them.</p>
</div>

<!-- ── SPENDING SCORE ─────────────────────────────────────────────── -->
<div class="dist-col-block">
  <div class="dist-col-header score-header">
    <span class="dist-col-name">&#127919; Spending Score</span>
    <span class="dist-pill">Numerical &nbsp;·&nbsp; Approximately Symmetric</span>
    <span class="dist-pill">Skew: &minus;0.047</span>
    <span class="dist-pill">Kurtosis: &minus;0.827</span>
    <span class="dist-pill">0 outliers</span>
  </div>
  <div class="dist-chart-wrap">
    <img src="{dist_score}" alt="Score distribution">
  </div>
  <div class="dist-stats-row">
    <div class="dstat"><div class="dstat-lbl">Min</div><div class="dstat-val score-txt">1</div></div>
    <div class="dstat"><div class="dstat-lbl">Q1</div><div class="dstat-val score-txt">34.75</div></div>
    <div class="dstat"><div class="dstat-lbl">Median</div><div class="dstat-val score-txt">50.0</div></div>
    <div class="dstat"><div class="dstat-lbl">Mean</div><div class="dstat-val score-txt">50.20</div></div>
    <div class="dstat"><div class="dstat-lbl">Q3</div><div class="dstat-val score-txt">73.0</div></div>
    <div class="dstat"><div class="dstat-lbl">Max</div><div class="dstat-val score-txt">99</div></div>
    <div class="dstat"><div class="dstat-lbl">IQR</div><div class="dstat-val score-txt">38.25</div></div>
    <div class="dstat"><div class="dstat-lbl">Std Dev</div><div class="dstat-val score-txt">25.82</div></div>
  </div>
  <p class="dist-insight">Mean ≈ Median ≈ 50 and skew ≈ 0: this is a <strong>near-perfect uniform distribution</strong>. Negative kurtosis (platykurtic) confirms a flat, wide spread — the mall has roughly equal numbers of low, medium, and high spenders. This is ideal for segmentation.</p>
</div>

<!-- ── GENDER ─────────────────────────────────────────────────────── -->
<div class="dist-col-block">
  <div class="dist-col-header gender-header">
    <span class="dist-col-name">&#9900; Gender</span>
    <span class="dist-pill">Categorical &nbsp;·&nbsp; Binary</span>
    <span class="dist-pill">Female: 56&thinsp;%</span>
    <span class="dist-pill">Male: 44&thinsp;%</span>
  </div>
  <div class="dist-chart-wrap">
    <img src="{dist_gender}" alt="Gender distribution">
  </div>
  <p class="dist-insight">A categorical column with only two values — no distribution shape applies. The split is <strong>slightly female-dominant (56 / 44)</strong>, close enough to balanced that gender alone is not a strong segmentation driver.</p>
</div>

<!-- ── SIDE-BY-SIDE BOX OVERVIEW ───────────────────────────────────── -->
<div class="dist-col-block" style="margin-top:20px">
  <div class="dist-col-header all-header">
    <span class="dist-col-name">&#128202; All Columns Compared</span>
    <span class="dist-pill">Normalised 0–1 for comparison</span>
  </div>
  <div class="dist-chart-wrap">
    <img src="{dist_allbox}" alt="All columns box plot">
  </div>
  <p class="dist-insight">Normalising to 0–1 puts all three numeric columns on the same scale. <strong>Spending Score has the widest IQR</strong> (most spread), <strong>Age is most compact</strong> with a small IQR relative to its range, and <strong>Income sits in between</strong> with 2 slight outliers visible above the whisker.</p>
</div>

<p class="story">Three numeric columns, three distinct distribution shapes. <strong>Age</strong> skews slightly right (more young adults than seniors). <strong>Income</strong> is roughly normal. <strong>Spending Score</strong> is nearly uniform — the rarest and most analytically valuable shape because every score band is well-represented, ensuring robust segmentation.</p>
"""),

    # ── DESCRIPTIVE STATS ─────────────────────────────────────────────────────
    ("sec-stats", "Descriptive Statistics", "Chapter 4 of 9 · The Numbers",
     "Descriptive Statistics",
     "Computed by Python — pandas .describe()",
     """
<table>
  <thead><tr><th>Metric</th><th>Age</th><th>Annual Income (k$)</th><th>Spending Score (1–100)</th></tr></thead>
  <tbody>
    <tr><td>Mean</td><td>38.85</td><td>60.56</td><td>50.20</td></tr>
    <tr><td>Median</td><td>36.0</td><td>61.5</td><td>50.0</td></tr>
    <tr><td>Std Dev</td><td>13.97</td><td>26.26</td><td>25.82</td></tr>
    <tr><td>Min</td><td>18</td><td>15</td><td>1</td></tr>
    <tr><td>Max</td><td>70</td><td>137</td><td>99</td></tr>
    <tr><td>Q1 (25&thinsp;%)</td><td>28.75</td><td>41.5</td><td>34.75</td></tr>
    <tr><td>Q3 (75&thinsp;%)</td><td>49.0</td><td>78.0</td><td>73.0</td></tr>
  </tbody>
</table>
<p class="story">The average customer is <strong>38 years old</strong>, earns around <strong>$60 k/year</strong>, and has a spending score right in the middle at <strong>50</strong>. The wide standard deviations for all three variables hint at rich variation — exactly what makes segmentation valuable.</p>
"""),

    # ── CORRELATION ───────────────────────────────────────────────────────────
    ("sec-corr", "Data Correlation", "Chapter 5 of 10 · How Columns Relate",
     "Data Correlation",
     "Pearson r · Scatter plots · Regression lines · Gender split — Python: pandas · scipy.stats",
     """
<!-- intro -->
<div class="dist-intro">
  Correlation tells us <strong>how much one column moves when another changes</strong>. A value near <strong>+1</strong> means they rise together; near <strong>−1</strong> they move in opposite directions; near <strong>0</strong> they are independent.
</div>

<!-- ── HEATMAP + BAR SIDE BY SIDE ────────────────────────────── -->
<div class="corr-top-row">
  <div class="corr-chart-card">
    <div class="corr-card-head">Pearson Correlation Matrix</div>
    <img src="{corr_heatmap}" alt="Correlation heatmap">
    <p class="corr-chart-note">Blue = positive &nbsp;·&nbsp; Red = negative &nbsp;·&nbsp; Darker = stronger</p>
  </div>
  <div class="corr-chart-card">
    <div class="corr-card-head">Pairwise Coefficient Overview</div>
    <img src="{corr_bar}" alt="Correlation bar chart">
    <p class="corr-chart-note">|r| &gt; 0.3 = moderate (amber) &nbsp;·&nbsp; thresholds shown as dashed lines</p>
  </div>
</div>

<!-- ── SCATTER MATRIX ────────────────────────────────────────── -->
<div class="corr-full-card" style="margin-bottom:18px">
  <div class="corr-card-head">Full Scatter Matrix — All Numeric Pairs</div>
  <div style="text-align:center;padding:10px 12px 6px">
    <img src="{corr_scatter_matrix}" alt="Scatter matrix" style="max-width:100%;border-radius:4px">
  </div>
  <p class="corr-chart-note" style="padding:0 14px 10px">Diagonal = histogram of that column &nbsp;·&nbsp; Off-diagonal = scatter + regression line &nbsp;·&nbsp; r value shown in each cell title</p>
</div>

<!-- ── PAIR CARDS ─────────────────────────────────────────────── -->
<!-- Age vs Income -->
<div class="pair-card">
  <div class="pair-header">
    <div class="pair-title">
      <span class="pair-col age-col">Age</span>
      <span class="pair-vs">vs</span>
      <span class="pair-col income-col">Annual Income</span>
    </div>
    <span class="pair-verdict verdict-none">Weak / No correlation</span>
  </div>
  <div class="pair-body">
    <div class="pair-chart">
      <img src="{corr_age_income}" alt="Age vs Income scatter">
    </div>
    <div class="pair-stats">
      <div class="pstat-row"><span class="pstat-lbl">Pearson r</span><span class="pstat-val">−0.012</span></div>
      <div class="pstat-row"><span class="pstat-lbl">R²</span><span class="pstat-val">0.0002</span></div>
      <div class="pstat-row"><span class="pstat-lbl">p-value</span><span class="pstat-val insig">0.862 (not significant)</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Slope</span><span class="pstat-val">−0.023</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Strength</span><span class="pstat-val">Weak / None</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Direction</span><span class="pstat-val">Negative (negligible)</span></div>
      <div class="pair-interp none-interp">
        <strong>No meaningful relationship.</strong> Knowing a customer's age tells you virtually nothing about their income. The mall attracts people of all income brackets at every life stage.
      </div>
    </div>
  </div>
</div>

<!-- Age vs Score -->
<div class="pair-card">
  <div class="pair-header">
    <div class="pair-title">
      <span class="pair-col age-col">Age</span>
      <span class="pair-vs">vs</span>
      <span class="pair-col score-col">Spending Score</span>
    </div>
    <span class="pair-verdict verdict-moderate">Moderate negative correlation ★</span>
  </div>
  <div class="pair-body">
    <div class="pair-chart">
      <img src="{corr_age_score}" alt="Age vs Score scatter">
    </div>
    <div class="pair-stats">
      <div class="pstat-row"><span class="pstat-lbl">Pearson r</span><span class="pstat-val sig">−0.327</span></div>
      <div class="pstat-row"><span class="pstat-lbl">R²</span><span class="pstat-val">0.107</span></div>
      <div class="pstat-row"><span class="pstat-lbl">p-value</span><span class="pstat-val sig">&lt;0.001 ✓ Significant</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Slope</span><span class="pstat-val">−0.605 per year</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Strength</span><span class="pstat-val">Moderate</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Direction</span><span class="pstat-val">Negative</span></div>
      <div class="pair-interp moderate-interp">
        <strong>Key finding — statistically significant.</strong> For every 1 year of age, spending score drops by ~0.6 points. R² = 0.107 means age explains ~11&thinsp;% of spending score variance. <em>Younger customers are meaningfully more engaged shoppers.</em>
      </div>
    </div>
  </div>
</div>

<!-- Income vs Score -->
<div class="pair-card">
  <div class="pair-header">
    <div class="pair-title">
      <span class="pair-col income-col">Annual Income</span>
      <span class="pair-vs">vs</span>
      <span class="pair-col score-col">Spending Score</span>
    </div>
    <span class="pair-verdict verdict-none">Weak / No correlation</span>
  </div>
  <div class="pair-body">
    <div class="pair-chart">
      <img src="{corr_income_score}" alt="Income vs Score scatter">
    </div>
    <div class="pair-stats">
      <div class="pstat-row"><span class="pstat-lbl">Pearson r</span><span class="pstat-val">+0.010</span></div>
      <div class="pstat-row"><span class="pstat-lbl">R²</span><span class="pstat-val">0.0001</span></div>
      <div class="pstat-row"><span class="pstat-lbl">p-value</span><span class="pstat-val insig">0.889 (not significant)</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Slope</span><span class="pstat-val">+0.010</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Strength</span><span class="pstat-val">Weak / None</span></div>
      <div class="pstat-row"><span class="pstat-lbl">Direction</span><span class="pstat-val">Positive (negligible)</span></div>
      <div class="pair-interp none-interp">
        <strong>Earning more ≠ spending more.</strong> This near-zero correlation is the most counter-intuitive finding in the dataset. High-income customers are just as likely to have a low spending score as a high one — which explains why the K-Means segmentation produces separate high-income / low-spender and high-income / high-spender clusters.
      </div>
    </div>
  </div>
</div>

<!-- Gender Split -->
<div class="corr-full-card">
  <div class="corr-card-head">Income vs Score — Split by Gender</div>
  <div style="text-align:center;padding:10px 12px 6px">
    <img src="{corr_gender_split}" alt="Gender split scatter" style="max-width:100%;border-radius:4px">
  </div>
  <p class="corr-chart-note" style="padding:0 14px 10px">Both genders show the same near-zero correlation — the Income / Score independence holds regardless of gender</p>
</div>

<!-- Summary table -->
<h3 class="sum-head" style="margin-top:20px">Correlation Summary</h3>
<table>
  <thead>
    <tr><th>Pair</th><th>r</th><th>R²</th><th>p-value</th><th>Strength</th><th>Significant?</th><th>Analyst Note</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Age vs Income</strong></td>
      <td>−0.012</td><td>0.000</td><td>0.862</td>
      <td><span class="badge b-mid">Weak</span></td>
      <td><span class="badge-info-sm">✗ No</span></td>
      <td>No relationship — income is age-independent</td>
    </tr>
    <tr>
      <td><strong>Age vs Score</strong></td>
      <td style="color:#991b1b;font-weight:700">−0.327</td><td>0.107</td><td>&lt;0.001</td>
      <td><span class="badge b-low">Moderate ★</span></td>
      <td><span class="badge-pass-sm">✓ Yes</span></td>
      <td>Younger shoppers spend more — only significant correlation</td>
    </tr>
    <tr>
      <td><strong>Income vs Score</strong></td>
      <td>+0.010</td><td>0.000</td><td>0.889</td>
      <td><span class="badge b-mid">Weak</span></td>
      <td><span class="badge-info-sm">✗ No</span></td>
      <td>High earners don't spend more — counter-intuitive</td>
    </tr>
  </tbody>
</table>

<p class="story"><strong>Only one significant correlation exists in this dataset: Age vs Spending Score (r = −0.327, p &lt; 0.001).</strong> Every year of age reduces expected spending score by ~0.6 points. Income, surprisingly, has zero predictive power over spending — a critical insight that rules out income-only marketing strategies and makes multi-variable segmentation essential.</p>
"""),

    # ── GENDER & AGE ──────────────────────────────────────────────────────────
    ("sec-gender-age", "Gender & Age", "Chapter 6 of 10 · Who Are They?",
     "Gender & Age Distribution",
     "matplotlib charts from raw CSV data",
     """
<div class="chart-grid">
  <div class="chart-box">
    <img src="{chart_gender_pie}" alt="Gender Pie">
    <p>56&thinsp;% Female · 44&thinsp;% Male</p>
  </div>
  <div class="chart-box">
    <img src="{chart_age_group}" alt="Age Group Bar">
    <p>Largest cohort: 30–39 (61 customers)</p>
  </div>
</div>
<p class="story">The mall skews slightly female. The <strong>30–39 age band dominates</strong>, followed by 20–29. Very young (&lt;20) and older (60+) shoppers are minority groups — an important nuance for campaign targeting.</p>
"""),

    # ── DISTRIBUTIONS ─────────────────────────────────────────────────────────
    ("sec-dist", "Income & Score Dist.", "Chapter 7 of 10 · How They Earn & Spend",
     "Income & Spending Score Distributions",
     "Histograms with mean and median reference lines — matplotlib",
     """
<div class="chart-grid">
  <div class="chart-box">
    <img src="{chart_income_hist}" alt="Income Histogram">
    <p>Income spread: $15 k – $137 k</p>
  </div>
  <div class="chart-box">
    <img src="{chart_score_hist}" alt="Score Histogram">
    <p>Score nearly uniform (mean ≈ 50)</p>
  </div>
</div>
<p class="story">Both income and spending score are <strong>broadly distributed</strong> with no strong single peak. This rules out simple "high income = high spender" thinking — the relationship is more nuanced.</p>
"""),

    # ── GENDER COMPARISON ─────────────────────────────────────────────────────
    ("sec-gender-cmp", "Gender Comparison", "Chapter 8 of 10 · Gender Deep-Dive",
     "Gender Comparison",
     "pandas groupby averages · matplotlib charts",
     """
<div class="chart-grid">
  <div class="chart-box">
    <img src="{chart_gender_avg}" alt="Gender Avg Bar">
    <p>Males earn slightly more; Females spend slightly more</p>
  </div>
  <div class="chart-box">
    <img src="{chart_income_vs_score_gender}" alt="Scatter by Gender">
    <p>No clear gender boundary in scatter space</p>
  </div>
</div>
<table style="margin-top:16px">
  <thead><tr><th>Gender</th><th>Avg Income (k$)</th><th>Avg Spending Score</th></tr></thead>
  <tbody>
    <tr><td>Female</td><td>59.25</td><td>51.53</td></tr>
    <tr><td>Male</td><td>62.23</td><td>48.51</td></tr>
  </tbody>
</table>
<p class="story">Gender differences are <strong>small but present</strong>. Males out-earn females slightly ($62 k vs $59 k) while females out-spend males (score 51.5 vs 48.5). Neither gap justifies gender-only targeting — context matters far more.</p>
"""),

    # ── AGE × SCORE ───────────────────────────────────────────────────────────
    ("sec-age-score", "Age × Score & Correlations", "Chapter 9 of 10 · What Drives Spending?",
     "Age × Spending Score & Correlations",
     "Box plot + Pearson correlation — pandas .corr() · matplotlib",
     """
<div class="full-chart">
  <img src="{chart_score_by_age_box}" alt="Score by Age Box">
</div>
<table class="corr-table" style="margin-top:18px">
  <thead><tr><th></th><th>Age</th><th>Income</th><th>Score</th></tr></thead>
  <tbody>
    <tr><td><strong>Age</strong></td><td>1.000</td><td>&#8722;0.012</td><td class="neg">&#8722;0.327</td></tr>
    <tr><td><strong>Income</strong></td><td>&#8722;0.012</td><td>1.000</td><td>0.010</td></tr>
    <tr><td><strong>Score</strong></td><td class="neg">&#8722;0.327</td><td>0.010</td><td>1.000</td></tr>
  </tbody>
</table>
<p class="story">The box plot reveals that <strong>younger shoppers (20–29) show the widest spending-score range</strong> and highest medians. The Pearson matrix confirms: Age has a moderate <em>negative</em> correlation with Score (−0.327). Income has virtually <em>zero</em> correlation with Score (0.010) — earning more does not predict spending more in this mall.</p>
"""),

    # ── SEGMENTATION ──────────────────────────────────────────────────────────
    ("sec-segments", "Customer Segments", "Chapter 10 of 10 · Know Your Customers",
     "Customer Segmentation (K-Means, k&thinsp;=&thinsp;5)",
     "scikit-learn StandardScaler + KMeans · matplotlib",
     """
<div class="chart-grid">
  <div class="chart-box">
    <img src="{chart_elbow}" alt="Elbow Curve">
    <p>Elbow method — optimal k&thinsp;=&thinsp;5</p>
  </div>
  <div class="chart-box">
    <img src="{chart_kmeans_clusters}" alt="K-Means Clusters">
    <p>5 distinct customer segments</p>
  </div>
</div>
<table style="margin-top:16px">
  <thead><tr><th>Segment</th><th>Avg Age</th><th>Avg Income (k$)</th><th>Avg Score</th><th>Profile</th></tr></thead>
  <tbody>
    <tr><td>Cluster A</td><td>42.7</td><td>55.3</td><td>49.5</td><td><span class="badge b-mid">Average All-Round</span></td></tr>
    <tr><td>Cluster B</td><td>32.7</td><td>86.5</td><td>82.1</td><td><span class="badge b-hi">High Income, High Spender &#9733;</span></td></tr>
    <tr><td>Cluster C</td><td>25.3</td><td>25.7</td><td>79.4</td><td><span class="badge b-hi">Low Income, High Spender</span></td></tr>
    <tr><td>Cluster D</td><td>41.1</td><td>88.2</td><td>17.1</td><td><span class="badge b-low">High Income, Low Spender</span></td></tr>
    <tr><td>Cluster E</td><td>45.2</td><td>26.3</td><td>20.9</td><td><span class="badge b-low">Low Income, Low Spender</span></td></tr>
  </tbody>
</table>
<p class="story"><strong>Cluster B is your golden segment</strong> — young, well-paid, and already spending enthusiastically. <strong>Cluster D is the hidden opportunity</strong>: wealthy shoppers who currently under-spend — the right promotion or loyalty programme could unlock significant revenue. Cluster C (young, lower income, high spenders) may be aspirational shoppers who respond well to affordable premium products.</p>
<ul class="insight-list" style="margin-top:14px">
  <li class="good"><strong>Best target:</strong> Cluster B — Young (avg 33), high income ($86.5 k), score 82. Premium buyers.</li>
  <li class="warn"><strong>Opportunity:</strong> Cluster D — High income ($88.2 k), score only 17. Activate with targeted campaigns.</li>
  <li class="warn"><strong>Youth drives spending:</strong> r = −0.33 (Age vs Score). Focus 20–29 cohort.</li>
  <li><strong>Income ≠ Spending:</strong> r = 0.01 — segment-based strategies outperform income-tier targeting.</li>
</ul>
"""),
]

# ── Build nav items & section HTML ───────────────────────────────────────────
nav_items_html = ""
sections_html = ""

for idx, (sec_id, nav_label, story_step, h2, sub, body) in enumerate(sections):
    active = ' class="active"' if idx == 0 else ""
    nav_items_html += f'<li{active} data-target="{sec_id}">{nav_label}</li>\n'

    # inject chart imgs
    for key in charts:
        body = body.replace("{" + key + "}", img(key))

    display = "block" if idx == 0 else "none"
    sections_html += f"""
<section id="{sec_id}" style="display:{display}">
  <div class="story-step">{story_step}</div>
  <h2>{h2}</h2>
  <p class="sub">{sub}</p>
  {body}
</section>
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mall Customers – Data Analysis Report</title>
<style>
/* ── Reset & base ─────────────────────────────────────────────────────── */
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;overflow:hidden}}
body{{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;
     background:#f7f8fa;color:#1f2328;font-size:14px;line-height:1.65;
     display:flex;flex-direction:column}}

/* ── Top header ──────────────────────────────────────────────────────── */
header{{background:#1f2328;color:#fff;padding:14px 24px;flex-shrink:0;
        display:flex;align-items:center;gap:16px}}
header h1{{font-size:18px;font-weight:700;letter-spacing:-0.3px;white-space:nowrap}}
header p{{color:#8b949e;font-size:12px;white-space:nowrap}}

/* ── 3-panel shell ───────────────────────────────────────────────────── */
.shell{{display:flex;flex:1;overflow:hidden}}

/* ── LEFT NAV (20%) ──────────────────────────────────────────────────── */
.nav-panel{{
  width:20%;min-width:170px;background:#1f2328;
  display:flex;flex-direction:column;overflow:hidden;flex-shrink:0}}
.nav-panel .brand{{
  padding:16px 18px 10px;color:#8b949e;font-size:11px;
  text-transform:uppercase;letter-spacing:.8px;border-bottom:1px solid #30363d}}
.nav-panel ul{{list-style:none;padding:10px 0;overflow-y:auto;flex:1}}
.nav-panel ul li{{
  padding:10px 18px;color:#cdd9e5;font-size:13px;cursor:pointer;
  border-left:3px solid transparent;transition:all .15s}}
.nav-panel ul li:hover{{background:#263340;color:#fff}}
.nav-panel ul li.active{{
  background:#263340;color:#3b82d4;border-left-color:#3b82d4;font-weight:600}}
.nav-footer{{padding:14px 18px;color:#57606a;font-size:11px;
            border-top:1px solid #30363d;line-height:1.5}}

/* ── CENTER CONTENT (60%) ────────────────────────────────────────────── */
.content-panel{{
  flex:1;overflow-y:auto;padding:28px 32px;background:#f7f8fa}}
.story-step{{
  font-size:11px;color:#57606a;text-transform:uppercase;
  letter-spacing:.8px;margin-bottom:6px}}
section h2{{
  font-size:19px;font-weight:700;color:#1f2328;
  border-left:4px solid #3b82d4;padding-left:12px;margin-bottom:4px}}
section .sub{{
  color:#57606a;font-size:12px;margin-bottom:20px;padding-left:16px}}
p.story{{
  margin-top:16px;font-size:14px;color:#3b464f;
  background:#eef5ff;border-left:3px solid #3b82d4;
  padding:10px 14px;border-radius:4px;line-height:1.65}}

/* ── RIGHT CONTROLS (20%) ────────────────────────────────────────────── */
.ctrl-panel{{
  width:20%;min-width:160px;background:#fff;border-left:1px solid #e5e7eb;
  display:flex;flex-direction:column;overflow:hidden;flex-shrink:0}}
.ctrl-panel .ctrl-head{{
  padding:14px 16px 10px;font-size:11px;color:#57606a;
  text-transform:uppercase;letter-spacing:.8px;
  border-bottom:1px solid #e5e7eb;background:#f7f8fa}}
.ctrl-body{{padding:14px 16px;overflow-y:auto;flex:1}}
.ctrl-block{{margin-bottom:22px}}
.ctrl-block h4{{
  font-size:12px;font-weight:700;color:#1f2328;
  margin-bottom:10px;text-transform:uppercase;letter-spacing:.5px}}
.stat-row{{display:flex;justify-content:space-between;
           padding:5px 0;border-bottom:1px solid #f0f0f0;font-size:13px}}
.stat-row:last-child{{border-bottom:none}}
.stat-lbl{{color:#57606a}}
.stat-val{{font-weight:600;color:#1f2328}}
.progress-bar{{height:5px;background:#e5e7eb;border-radius:3px;margin-top:4px}}
.progress-fill{{height:5px;border-radius:3px;background:#3b82d4}}
.segment-pill{{
  display:flex;align-items:center;gap:8px;
  padding:6px 0;border-bottom:1px solid #f0f0f0;font-size:12px}}
.segment-pill:last-child{{border-bottom:none}}
.dot{{width:10px;height:10px;border-radius:50%;flex-shrink:0}}
.seg-name{{color:#1f2328;font-weight:600}}
.seg-desc{{color:#57606a;font-size:11px}}
.insight-pill{{
  padding:7px 10px;border-radius:5px;font-size:12px;
  margin-bottom:7px;border-left:3px solid #3b82d4;background:#f0f6ff}}
.insight-pill.warn{{border-color:#f59e0b;background:#fffbeb}}
.insight-pill.good{{border-color:#10b981;background:#ecfdf5}}

/* ── Shared content components ───────────────────────────────────────── */
.kpi-row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px}}
.kpi{{background:#fff;border:1px solid #e5e7eb;border-radius:8px;
      padding:14px 16px;text-align:center}}
.kpi .val{{font-size:26px;font-weight:700;color:#3b82d4}}
.kpi .lbl{{font-size:11px;color:#57606a;margin-top:3px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
th{{background:#f7f8fa;text-align:left;padding:8px 10px;
    border-bottom:2px solid #e5e7eb;font-weight:600;color:#57606a;
    font-size:11px;text-transform:uppercase;letter-spacing:.5px}}
td{{padding:8px 10px;border-bottom:1px solid #f0f0f0;vertical-align:middle}}
tr:last-child td{{border-bottom:none}}
tr:hover td{{background:#fafbfc}}
.badge{{display:inline-block;padding:3px 8px;border-radius:10px;
        font-size:11px;font-weight:600}}
.b-mid{{background:#dbeafe;color:#1d4ed8}}
.b-hi{{background:#d1fae5;color:#065f46}}
.b-low{{background:#fee2e2;color:#991b1b}}
.chart-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));
             gap:16px;margin-top:4px}}
.chart-box{{background:#fff;border:1px solid #e5e7eb;border-radius:8px;
            padding:10px;text-align:center}}
.chart-box img{{max-width:100%;height:auto;border-radius:4px}}
.chart-box p{{font-size:11px;color:#57606a;margin-top:6px}}
.full-chart{{margin-top:4px;background:#fff;border:1px solid #e5e7eb;
             border-radius:8px;padding:10px;text-align:center}}
.full-chart img{{max-width:100%;height:auto;border-radius:4px}}
.insight-list{{list-style:none;padding:0;margin-top:12px}}
.insight-list li{{padding:8px 11px;border-left:3px solid #3b82d4;
                  background:#f0f6ff;border-radius:4px;
                  margin-bottom:7px;font-size:13px}}
.insight-list li.warn{{border-color:#f59e0b;background:#fffbeb}}
.insight-list li.good{{border-color:#10b981;background:#ecfdf5}}
.corr-table td.neg{{color:#991b1b;font-weight:600}}

/* ── Nav arrows ──────────────────────────────────────────────────────── */
.nav-arrows{{
  display:flex;gap:8px;padding:12px 18px;
  border-top:1px solid #30363d;flex-shrink:0}}
.nav-arrows button{{
  flex:1;padding:7px 0;border:1px solid #30363d;background:#263340;
  color:#cdd9e5;border-radius:5px;cursor:pointer;font-size:12px}}
.nav-arrows button:hover{{background:#3b82d4;border-color:#3b82d4;color:#fff}}
.nav-arrows button:disabled{{opacity:.3;cursor:default}}

/* ── Progress dots ───────────────────────────────────────────────────── */
.progress-dots{{
  display:flex;gap:6px;justify-content:center;
  padding:10px 0;border-top:1px solid #30363d}}
.progress-dots span{{
  width:7px;height:7px;border-radius:50%;background:#30363d;
  transition:background .2s;cursor:pointer}}
.progress-dots span.active{{background:#3b82d4}}

/* ── About Data section ──────────────────────────────────────────────── */
.about-desc{{background:#fff;border:1px solid #e5e7eb;border-radius:8px;
             padding:16px 18px;margin-bottom:16px;font-size:14px;color:#3b464f;line-height:1.7}}

/* colour legend row */
.col-legend{{display:flex;flex-wrap:wrap;gap:12px;
             margin-bottom:12px;align-items:center}}
.leg-item{{display:flex;align-items:center;gap:5px;font-size:12px;color:#57606a}}
.leg-dot{{width:12px;height:12px;border-radius:3px;flex-shrink:0}}
.dot-id{{background:#e0d7ff}}
.dot-cat{{background:#fce7f3}}
.dot-num{{background:#dbeafe}}
.dot-female{{background:#fce7f3}}
.dot-male{{background:#dbeafe}}

/* scrollable data table wrapper — split header + scrollable body */
.data-table-wrap{{
  border:1px solid #e5e7eb;border-radius:8px;overflow:hidden;
  margin-bottom:6px;background:#fff}}
.data-table{{width:100%;border-collapse:collapse;font-size:13px;table-layout:fixed}}

/* fixed header table */
.dt-head{{width:100%}}
/* scrollable body div */
.dt-scroll{{max-height:calc(7 * 38px);overflow-y:auto}}
.dt-body{{width:100%}}

/* column colour bands */
.data-table th.col-id,
.data-table td.col-id{{background:#f5f3ff;color:#5b21b6}}
.data-table th.col-cat,
.data-table td.col-cat{{background:#fdf2f8;color:#9d174d}}
.data-table th.col-num,
.data-table td.col-num{{background:#eff6ff;color:#1e40af}}

/* header cells */
.data-table thead tr th{{
  padding:9px 12px;font-size:11px;font-weight:700;
  text-transform:uppercase;letter-spacing:.5px;
  border-bottom:2px solid #e5e7eb;white-space:nowrap}}
/* body cells */
.data-table tbody tr td{{padding:9px 12px;border-bottom:1px solid #f0f0f0;line-height:1}}
.data-table tbody tr:last-child td{{border-bottom:none}}
.data-table tbody tr:hover td{{filter:brightness(.96)}}

/* col-tag badges inside th */
.col-tag{{display:inline-block;margin-left:6px;padding:1px 5px;
          border-radius:4px;font-size:9px;font-weight:700;
          letter-spacing:.5px;vertical-align:middle}}
.tag-id{{background:#ede9fe;color:#5b21b6}}
.tag-cat{{background:#fce7f3;color:#9d174d}}
.tag-num{{background:#dbeafe;color:#1d4ed8}}

/* gender value chips */
.val-female{{display:inline-block;padding:1px 8px;border-radius:10px;
             background:#fce7f3;color:#9d174d;font-size:12px;font-weight:600}}
.val-male{{display:inline-block;padding:1px 8px;border-radius:10px;
           background:#dbeafe;color:#1d4ed8;font-size:12px;font-weight:600}}

.table-note{{font-size:11px;color:#8b949e;margin-bottom:16px;padding-left:4px}}

/* column description cards */
.col-desc-grid{{
  display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));
  gap:10px;margin-top:16px;margin-bottom:4px}}
.col-desc-card{{border-radius:8px;padding:12px 14px;font-size:13px;
                border:1px solid transparent}}
.id-card{{background:#f5f3ff;border-color:#ddd6fe}}
.cat-card{{background:#fdf2f8;border-color:#fbcfe8}}
.num-card{{background:#eff6ff;border-color:#bfdbfe}}
.col-desc-head{{font-weight:700;font-size:12px;margin-bottom:5px;
                display:flex;align-items:center;gap:6px}}
.col-desc-body{{color:#57606a;font-size:12px;line-height:1.55}}

/* ── Data Cleaning section ───────────────────────────────────────────── */
.verdict-banner{{
  display:flex;align-items:flex-start;gap:14px;
  padding:14px 18px;border-radius:8px;margin-bottom:20px;
  border:1px solid transparent}}
.verdict-clean{{background:#ecfdf5;border-color:#6ee7b7}}
.verdict-icon{{font-size:24px;font-weight:700;color:#059669;line-height:1;flex-shrink:0;margin-top:2px}}
.verdict-title{{font-size:15px;font-weight:700;color:#065f46}}
.verdict-sub{{font-size:13px;color:#047857;margin-top:3px}}
.checks-grid{{
  display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));
  gap:14px;margin-bottom:22px}}
.check-card{{border-radius:8px;border:1px solid #e5e7eb;overflow:hidden;background:#fff}}
.check-card.pass{{border-color:#bbf7d0}}
.check-card.info{{border-color:#fde68a}}
.check-header{{
  display:flex;align-items:center;gap:8px;padding:10px 14px;
  background:#f7f8fa;border-bottom:1px solid #e5e7eb}}
.check-card.pass .check-header{{background:#f0fdf4;border-color:#bbf7d0}}
.check-card.info .check-header{{background:#fffbeb;border-color:#fde68a}}
.check-icon{{font-size:13px;font-weight:900;width:20px;height:20px;border-radius:50%;
            display:inline-flex;align-items:center;justify-content:center;flex-shrink:0}}
.pass-icon{{background:#dcfce7;color:#15803d}}
.info-icon{{background:#fef3c7;color:#b45309}}
.check-label{{flex:1;font-size:13px;font-weight:600;color:#1f2328}}
.check-badge{{padding:2px 8px;border-radius:10px;font-size:10px;font-weight:700;letter-spacing:.5px}}
.badge-pass{{background:#dcfce7;color:#15803d}}
.badge-info{{background:#fef3c7;color:#b45309}}
.check-body{{padding:12px 14px}}
.ba-row{{display:flex;align-items:center;gap:8px;margin-bottom:10px}}
.ba-box{{flex:1;padding:9px 11px;border-radius:6px;border:1px solid #e5e7eb;font-size:12px}}
.before{{background:#fef2f2;border-color:#fecaca}}
.after{{background:#f0fdf4;border-color:#bbf7d0}}
.after-keep{{background:#fffbeb;border-color:#fde68a}}
.ba-arrow{{font-size:16px;color:#57606a;flex-shrink:0}}
.ba-lbl{{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.5px;margin-bottom:3px}}
.ba-val{{font-size:13px;font-weight:700;color:#1f2328}}
.ba-sub{{font-size:11px;color:#57606a;margin-top:2px}}
.check-desc{{font-size:12px;color:#57606a;line-height:1.55}}
.check-desc code{{background:#f0f0f0;padding:1px 5px;border-radius:3px;font-size:11px;font-family:monospace}}
.sum-head{{font-size:14px;font-weight:700;color:#1f2328;margin:4px 0 10px;
           border-left:4px solid #10b981;padding-left:10px}}
.clean-summary-table{{width:100%;border-collapse:collapse;font-size:12px;margin-bottom:12px}}
.clean-summary-table th{{
  background:#f7f8fa;text-align:left;padding:7px 10px;
  border-bottom:2px solid #e5e7eb;font-size:11px;text-transform:uppercase;
  letter-spacing:.4px;color:#57606a;font-weight:700}}
.clean-summary-table td{{
  padding:7px 10px;border-bottom:1px solid #f0f0f0;vertical-align:middle}}
.clean-summary-table tr:last-child td{{border-bottom:none}}
.clean-summary-table tr:hover td{{background:#fafbfc}}
.clean-summary-table code{{background:#f0f0f0;padding:1px 5px;border-radius:3px;font-size:11px;font-family:monospace}}
.badge-pass-sm{{display:inline-flex;align-items:center;gap:4px;
               padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;
               background:#dcfce7;color:#15803d}}
.badge-info-sm{{display:inline-flex;align-items:center;gap:4px;
               padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;
               background:#fef3c7;color:#b45309}}

/* ── Data Distribution section ──────────────────────────────────────── */
.dist-intro{{
  background:#fff;border:1px solid #e5e7eb;border-radius:8px;
  padding:13px 16px;margin-bottom:20px;font-size:13px;color:#3b464f;line-height:1.65}}

/* per-column block */
.dist-col-block{{
  background:#fff;border:1px solid #e5e7eb;border-radius:10px;
  overflow:hidden;margin-bottom:18px}}

/* colour-coded column header bar */
.dist-col-header{{
  display:flex;flex-wrap:wrap;align-items:center;gap:8px;
  padding:10px 14px;border-bottom:1px solid #e5e7eb}}
.age-header{{background:#eff6ff}}
.income-header{{background:#fff1f2}}
.score-header{{background:#fffbeb}}
.gender-header{{background:#fdf2f8}}
.all-header{{background:#f7f8fa}}

.dist-col-name{{font-size:14px;font-weight:700;color:#1f2328;margin-right:4px}}
.dist-pill{{
  padding:2px 9px;border-radius:10px;font-size:11px;font-weight:500;
  background:#f0f0f0;color:#57606a}}
.warn-pill{{background:#fef3c7;color:#b45309;font-weight:600}}

/* chart inside block */
.dist-chart-wrap{{padding:12px 16px 8px;text-align:center}}
.dist-chart-wrap img{{max-width:100%;height:auto;border-radius:4px}}

/* mini stats row */
.dist-stats-row{{
  display:flex;flex-wrap:wrap;gap:0;
  border-top:1px solid #f0f0f0;border-bottom:1px solid #f0f0f0}}
.dstat{{
  flex:1;min-width:80px;padding:8px 10px;text-align:center;
  border-right:1px solid #f0f0f0}}
.dstat:last-child{{border-right:none}}
.dstat-lbl{{font-size:10px;color:#8b949e;text-transform:uppercase;letter-spacing:.5px}}
.dstat-val{{font-size:14px;font-weight:700;margin-top:2px}}
.age-txt{{color:#2563eb}}
.income-txt{{color:#dc2626}}
.score-txt{{color:#d97706}}

/* per-column insight paragraph */
.dist-insight{{
  padding:10px 16px 12px;font-size:13px;color:#3b464f;line-height:1.6}}

/* ── Correlation section ─────────────────────────────────────────────── */
.corr-top-row{{
  display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:18px}}
.corr-chart-card{{
  background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden}}
.corr-full-card{{
  background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden}}
.corr-card-head{{
  padding:9px 14px;font-size:12px;font-weight:700;color:#57606a;
  text-transform:uppercase;letter-spacing:.5px;
  background:#f7f8fa;border-bottom:1px solid #e5e7eb}}
.corr-chart-card img{{max-width:100%;height:auto;display:block;padding:10px}}
.corr-chart-note{{
  font-size:11px;color:#8b949e;padding:6px 14px 10px;border-top:1px solid #f0f0f0}}

/* pair cards */
.pair-card{{
  background:#fff;border:1px solid #e5e7eb;border-radius:10px;
  overflow:hidden;margin-bottom:16px}}
.pair-header{{
  display:flex;align-items:center;justify-content:space-between;
  padding:10px 16px;background:#f7f8fa;border-bottom:1px solid #e5e7eb;
  flex-wrap:wrap;gap:8px}}
.pair-title{{display:flex;align-items:center;gap:8px}}
.pair-col{{
  padding:3px 10px;border-radius:12px;font-size:12px;font-weight:700}}
.age-col{{background:#dbeafe;color:#1d4ed8}}
.income-col{{background:#fee2e2;color:#991b1b}}
.score-col{{background:#fef3c7;color:#92400e}}
.pair-vs{{font-size:12px;color:#8b949e;font-weight:500}}
.pair-verdict{{
  padding:3px 10px;border-radius:12px;font-size:12px;font-weight:600}}
.verdict-none{{background:#f0f0f0;color:#57606a}}
.verdict-moderate{{background:#fef3c7;color:#92400e}}
.verdict-strong{{background:#dcfce7;color:#15803d}}

.pair-body{{display:grid;grid-template-columns:1.6fr 1fr;gap:0}}
.pair-chart{{padding:10px 12px;border-right:1px solid #f0f0f0}}
.pair-chart img{{max-width:100%;height:auto;border-radius:4px}}
.pair-stats{{padding:14px;display:flex;flex-direction:column;gap:0}}
.pstat-row{{
  display:flex;justify-content:space-between;align-items:flex-start;
  padding:5px 0;border-bottom:1px solid #f5f5f5;font-size:12px;gap:8px}}
.pstat-row:last-child{{border-bottom:none}}
.pstat-lbl{{color:#8b949e;white-space:nowrap;flex-shrink:0}}
.pstat-val{{font-weight:600;color:#1f2328;text-align:right}}
.pstat-val.sig{{color:#15803d}}
.pstat-val.insig{{color:#b45309;font-weight:400}}
.pair-interp{{
  margin-top:10px;padding:9px 11px;border-radius:6px;
  font-size:12px;line-height:1.55}}
.none-interp{{background:#f7f8fa;border-left:3px solid #cbd5e1;color:#57606a}}
.moderate-interp{{background:#fffbeb;border-left:3px solid #f59e0b;color:#78350f}}
</style>
</head>
<body>
<header>
  <h1>Mall Customers &#8211; Data Analysis Report</h1>
  <p>200 customers &nbsp;&#183;&nbsp; Python: pandas &middot; scikit-learn &middot; matplotlib</p>
</header>

<div class="shell">

  <!-- ── LEFT NAV ── -->
  <nav class="nav-panel">
    <div class="brand">Analysis Chapters</div>
    <ul id="nav-list">
{nav_items_html}    </ul>
    <div class="progress-dots" id="dots"></div>
    <div class="nav-arrows">
      <button id="btn-prev" disabled>&#8592; Prev</button>
      <button id="btn-next">Next &#8594;</button>
    </div>
    <div class="nav-footer">
      Mall Customers CSV<br>
      Analysis via Python<br>
      Made with IBM Bob
    </div>
  </nav>

  <!-- ── CENTER CONTENT ── -->
  <main class="content-panel" id="content">
{sections_html}
  </main>

  <!-- ── RIGHT CONTROLS ── -->
  <aside class="ctrl-panel">
    <div class="ctrl-head">Quick Stats</div>
    <div class="ctrl-body">

      <div class="ctrl-block">
        <h4>Dataset</h4>
        <div class="stat-row"><span class="stat-lbl">Records</span><span class="stat-val">200</span></div>
        <div class="stat-row"><span class="stat-lbl">Missing rows</span><span class="stat-val">0</span></div>
        <div class="stat-row"><span class="stat-lbl">Columns</span><span class="stat-val">5</span></div>
        <div class="stat-row"><span class="stat-lbl">Female</span><span class="stat-val">56&thinsp;%</span></div>
        <div class="stat-row"><span class="stat-lbl">Male</span><span class="stat-val">44&thinsp;%</span></div>
      </div>

      <div class="ctrl-block">
        <h4>Age</h4>
        <div class="stat-row"><span class="stat-lbl">Mean</span><span class="stat-val">38.85</span></div>
        <div class="stat-row"><span class="stat-lbl">Median</span><span class="stat-val">36.0</span></div>
        <div class="stat-row"><span class="stat-lbl">Std Dev</span><span class="stat-val">13.97</span></div>
        <div class="stat-row"><span class="stat-lbl">Range</span><span class="stat-val">18 – 70</span></div>
      </div>

      <div class="ctrl-block">
        <h4>Income (k$)</h4>
        <div class="stat-row"><span class="stat-lbl">Mean</span><span class="stat-val">60.56</span></div>
        <div class="stat-row"><span class="stat-lbl">Median</span><span class="stat-val">61.5</span></div>
        <div class="stat-row"><span class="stat-lbl">Std Dev</span><span class="stat-val">26.26</span></div>
        <div class="stat-row"><span class="stat-lbl">Range</span><span class="stat-val">15 – 137</span></div>
        <div class="progress-bar"><div class="progress-fill" style="width:44%"></div></div>
        <div style="font-size:10px;color:#57606a;margin-top:3px">Position of mean in range</div>
      </div>

      <div class="ctrl-block">
        <h4>Spending Score</h4>
        <div class="stat-row"><span class="stat-lbl">Mean</span><span class="stat-val">50.20</span></div>
        <div class="stat-row"><span class="stat-lbl">Median</span><span class="stat-val">50.0</span></div>
        <div class="stat-row"><span class="stat-lbl">Std Dev</span><span class="stat-val">25.82</span></div>
        <div class="stat-row"><span class="stat-lbl">Range</span><span class="stat-val">1 – 99</span></div>
        <div class="progress-bar"><div class="progress-fill" style="width:50%"></div></div>
        <div style="font-size:10px;color:#57606a;margin-top:3px">Position of mean in range</div>
      </div>

      <div class="ctrl-block">
        <h4>Segments (k=5)</h4>
        <div class="segment-pill"><div class="dot" style="background:#3b82d4"></div><div><div class="seg-name">Cluster A</div><div class="seg-desc">Average All-Round</div></div></div>
        <div class="segment-pill"><div class="dot" style="background:#10b981"></div><div><div class="seg-name">Cluster B &#9733;</div><div class="seg-desc">High Inc · High Score</div></div></div>
        <div class="segment-pill"><div class="dot" style="background:#f59e0b"></div><div><div class="seg-name">Cluster C</div><div class="seg-desc">Low Inc · High Score</div></div></div>
        <div class="segment-pill"><div class="dot" style="background:#e05252"></div><div><div class="seg-name">Cluster D</div><div class="seg-desc">High Inc · Low Score</div></div></div>
        <div class="segment-pill"><div class="dot" style="background:#7c5cd8"></div><div><div class="seg-name">Cluster E</div><div class="seg-desc">Low Inc · Low Score</div></div></div>
      </div>

      <div class="ctrl-block">
        <h4>Top Insights</h4>
        <div class="insight-pill good"><strong>Cluster B</strong> — Best premium target</div>
        <div class="insight-pill warn"><strong>Cluster D</strong> — Untapped revenue</div>
        <div class="insight-pill warn"><strong>Youth spends most</strong> — r = −0.33</div>
        <div class="insight-pill"><strong>Income ≠ Spending</strong> — r = 0.01</div>
      </div>

    </div>
  </aside>

</div>

<script>
(function(){{
  var sections = document.querySelectorAll('main section');
  var navItems = document.querySelectorAll('#nav-list li');
  var dotsContainer = document.getElementById('dots');
  var btnPrev = document.getElementById('btn-prev');
  var btnNext = document.getElementById('btn-next');
  var current = 0;
  var total = sections.length;

  // Build dots
  for(var i=0;i<total;i++){{
    var d = document.createElement('span');
    if(i===0) d.className='active';
    (function(idx){{ d.addEventListener('click',function(){{ goto(idx); }}); }})(i);
    dotsContainer.appendChild(d);
  }}

  function goto(idx){{
    sections[current].style.display='none';
    navItems[current].classList.remove('active');
    dotsContainer.children[current].classList.remove('active');
    current=idx;
    sections[current].style.display='block';
    navItems[current].classList.add('active');
    dotsContainer.children[current].classList.add('active');
    document.getElementById('content').scrollTop=0;
    btnPrev.disabled=(current===0);
    btnNext.disabled=(current===total-1);
  }}

  navItems.forEach(function(li,i){{
    li.addEventListener('click',function(){{ goto(i); }});
  }});

  btnPrev.addEventListener('click',function(){{ if(current>0) goto(current-1); }});
  btnNext.addEventListener('click',function(){{ if(current<total-1) goto(current+1); }});
}})();
</script>
</body>
</html>"""

out_path = "Mall_Customers_Report.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"3-panel report written → {out_path}  ({len(html):,} bytes)")
