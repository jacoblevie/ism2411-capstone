"""
ISM2411 Capstone - Arena Ticket Sales Analysis
Author: Jacob Levie
Date:   12/4/2026

Business Questions:
  1. Which events bring in the most revenue, and in which months?
  2. Do last-minute buyers pay more, and how do they buy?
  3. What happened in August?

AI Disclosure: [What, if anything, you used AI for]
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# - 1. LOAD ----------------------------------
DATA_FILE = "data/capstone_ticket_sales.csv"   # - your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# - 2. CLEAN --------------------------------
# Document every decision with a comment explaining WHY.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential identifiers
# Reason: cannot attribute revenue without a purchase date
df = df.dropna(subset=["purchase_date"])

# Parse purchase_date — coerce bad dates to NaT
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")

# Fix ticket_price: strip "$" and ",", convert to float
df["ticket_price"] = df["ticket_price"].str.replace("$", "", regex=False)
df["ticket_price"] = df["ticket_price"].str.replace(",", "", regex=False).astype(float)

# Exclude returns (negative ticket_price)
# Reason: question focuses on forward sales; returns analyzed separately
df = df[df["ticket_price"] >= 0]

# Remove impossible values that describe() reveals
# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["tickets"] != 9999]

# Fill missing tickets with median (low %, aggregate impact minimal)
df["tickets"] = df["tickets"].fillna(df["tickets"].median())

# Fix category typos: case and spaces first, then the misspellings
# that value_counts() shows
print(df['event_type'].str.lower().str.strip().value_counts())
df["event_type"] = df["event_type"].str.strip().str.title()
df["event_type"] = df["event_type"].replace(
    {"Concrt": "Concert", "Family  Show": "Family Show"}
)

# Remove duplicates
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# -- 3. DERIVED COLUMNS ---------------------------------------
df["revenue"] = df["ticket_price"] * df["tickets"]
df["month"] = df["purchase_date"].dt.month
df["quarter"] = df["purchase_date"].dt.quarter

# -- 4. DESCRIPTIVE SUMMARY -----------------------------------
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by sales channel:")
print(df.groupby("sales_channel")["revenue"].sum().sort_values(ascending=False))

# -- 5. BUSINESS QUESTION 1 ------------------------------------
# [State your question in a comment]
# [Your analysis code here]
# [Your chart code here - with title, axis labels, savefig, show]
# [Write a one-sentence finding in a comment]

# -- 6. BUSINESS QUESTION 2 ------------------------------------
# [State your question]
# [Analysis + chart]

# -- 7. BUSINESS QUESTION 3 ------------------------------------
# [State your question]
# [Analysis + chart]

# -- 8. SAVE CLEAN DATA ----------------------------------------
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")