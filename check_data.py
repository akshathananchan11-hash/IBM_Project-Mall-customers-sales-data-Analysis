"""Thorough data quality audit of Mall_Customers.csv"""
import pandas as pd
import numpy as np

df = pd.read_csv("Mall_Customers.csv")
df.columns = ["CustomerID", "Gender", "Age", "Income", "Score"]

print("=" * 55)
print("1. SHAPE")
print(f"   Rows: {df.shape[0]}  |  Columns: {df.shape[1]}")

print("\n2. DTYPES")
print(df.dtypes)

print("\n3. MISSING VALUES")
print(df.isnull().sum())
print(f"   Total missing: {df.isnull().sum().sum()}")

print("\n4. DUPLICATES")
print(f"   Exact duplicate rows : {df.duplicated().sum()}")
print(f"   Duplicate CustomerIDs: {df['CustomerID'].duplicated().sum()}")

print("\n5. UNIQUE VALUES (categorical)")
print(f"   Gender unique: {df['Gender'].unique()}")
print(f"   Gender value counts:\n{df['Gender'].value_counts()}")

print("\n6. NUMERIC RANGES")
for col in ["CustomerID", "Age", "Income", "Score"]:
    print(f"   {col}: min={df[col].min()}, max={df[col].max()}, "
          f"mean={df[col].mean():.2f}, std={df[col].std():.2f}")

print("\n7. OUTLIERS (IQR method, 1.5x)")
for col in ["Age", "Income", "Score"]:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    low  = Q1 - 1.5 * IQR
    high = Q3 + 1.5 * IQR
    outliers = df[(df[col] < low) | (df[col] > high)]
    print(f"   {col}: Q1={Q1}, Q3={Q3}, IQR={IQR}, "
          f"fence=[{low:.1f}, {high:.1f}], outliers={len(outliers)}")
    if len(outliers):
        print(f"      rows: {outliers[col].tolist()}")

print("\n8. WHITESPACE / CASE ISSUES (Gender)")
print(f"   Values with leading/trailing space: {(df['Gender'] != df['Gender'].str.strip()).sum()}")
raw_unique = df['Gender'].str.strip().str.lower().unique()
print(f"   Normalised unique values: {raw_unique}")

print("\n9. CUSTOMERID CONTINUITY")
expected = set(range(1, 201))
actual   = set(df["CustomerID"])
missing  = expected - actual
extra    = actual - expected
print(f"   Expected 1-200, missing IDs: {sorted(missing)}")
print(f"   Unexpected IDs: {sorted(extra)}")

print("\n10. AGE / INCOME / SCORE — DOMAIN VALIDITY")
print(f"   Age < 0 or > 120 : {len(df[(df['Age'] < 0) | (df['Age'] > 120)])}")
print(f"   Income <= 0       : {len(df[df['Income'] <= 0])}")
print(f"   Score < 1 or > 100: {len(df[(df['Score'] < 1) | (df['Score'] > 100)])}")

print("\n11. SAMPLE HEAD")
print(df.head(5).to_string())
print("\n=== AUDIT COMPLETE ===")
