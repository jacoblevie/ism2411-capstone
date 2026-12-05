"""
ISM2411 Capstone - Arena Ticket Sales Analysis
Author: Jacob Levie
Date:   12/4/2026

Business Questions:
  1. Which events bring in the most revenue, and in which months?
  2. Do last-minute buyers pay more, and how do they buy?
  3. What happened in August?

AI Disclosure: I used ChatGPT to help with the code for creating graphs 2 and 3. Graph 1, I used AI to help debug, but wrote the code myself with my past labs as a reference.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.ticker as ticker

# - 1. LOAD ----------------------------------
DATA_FILE = "data/capstone_ticket_sales.csv"   # - your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.columns.tolist()) 

# Check what the dataset looks like, generally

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
# Create columns for revenue, month, and quarter to help answer the business questions

# -- 4. DESCRIPTIVE SUMMARY -----------------------------------
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by sales channel:")
print(df.groupby("sales_channel")["revenue"].sum().sort_values(ascending=False))
# Print statistics about revenue by sales channel to get a glimpse at the sales channels and confirm the data is clean

# -- 5. BUSINESS QUESTION 1 ------------------------------------
# Which events bring in the most revenue?
by_event = df.groupby("event_type")["revenue"].sum().reset_index()
by_event = by_event.sort_values("revenue", ascending=False)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=by_event,
    x="event_type",
    y="revenue",
    hue="event_type",
    palette="viridis",
    legend=False,
    errorbar=None
)

plt.title("Revenue by Event Type", fontsize=16)
plt.xlabel("Event Type", fontsize=12)
plt.ylabel("Total Revenue ($)", fontsize=12)

# Format y-axis with dollar signs and commas
plt.gca().yaxis.set_major_formatter(
    ticker.StrMethodFormatter('${x:,.0f}')
)

plt.tight_layout()
plt.savefig('charts/business_question_1_revenue_by_event.png')
plt.show()

# Concert is clearly the top revenue generator, followed by all other categories very low. We could infer from this that the arena should focus on booking more concerts, as they are the most profitable events.

# -- 6. BUSINESS QUESTION 2 ------------------------------------
# When do the majority of purchases occur for each sales channel?

# Categorize purchases based on how close they were to the event
df["purchase_timing"] = pd.cut(
    df["days_before_event"],
    bins=[-1, 1, 7, 30, float("inf")],
    labels=["Last Minute (0-1 days)", "Within a Week", "Within a Month", "Early (30+ days)"]
)

# Compare sales channels by purchase timing
channel_timing = df.groupby(
    ["purchase_timing", "sales_channel"],
    observed=False
).size().reset_index(name="purchases")

plt.figure(figsize=(10, 6))

sns.barplot(
    data=channel_timing,
    x="purchase_timing",
    y="purchases",
    hue="sales_channel",
    palette="viridis",
    errorbar=None
)

plt.title("Sales Channels by Purchase Timing")
plt.xlabel("Purchase Timing")
plt.ylabel("Number of Purchases")
plt.legend(title="Sales Channel")

plt.tight_layout()
plt.savefig('charts/business_question_2_sales_channels_by_timing.png')
plt.show()

# Website often pays earlier, while Mobile app tends to pay the latest. This suggests that the arena should focus on improving the mobile app experience to encourage earlier purchases.

# -- 7. BUSINESS QUESTION 3 ------------------------------------
# Which events gather the most revenue in August, and what differences do we notice from the year-round graph?

# Filter dataset to August purchases
august_data = df[df["month"] == 8]

# Calculate August performance by event type
august_summary = august_data.groupby("event_type").agg(
    total_revenue=("revenue", "sum"),
    tickets_sold=("tickets", "sum"),
    total_orders=("order_id", "count")
).reset_index()

# Display August statistics
print("\nAugust Performance Summary:")
print("Total Revenue: $", round(august_data["revenue"].sum(), 2))
print("Total Tickets Sold:", august_data["tickets"].sum())
print("Total Orders:", len(august_data))
print("\nPerformance by Event Type:")
print(august_summary.sort_values("total_revenue", ascending=False))

# Graph August revenue by event type
plt.figure(figsize=(10, 6))

sns.barplot(
    data=august_summary,
    x="event_type",
    y="total_revenue",
    hue="event_type",
    palette="magma",
    legend=False,
    errorbar=None
)

plt.title("August Revenue by Event Type")
plt.xlabel("Event Type")
plt.ylabel("Total Revenue ($)")
plt.gca().yaxis.set_major_formatter(
    ticker.StrMethodFormatter('${x:,.0f}')
)

plt.tight_layout()
plt.savefig('charts/business_question_3_august_revenue_by_event.png')
plt.show()

# With this graph, we can see august revenue by event, to see what performed the best during august specifically. This could give us insights on seasonal performance, and we see that concerts still outperform, but hockey and basketball are likely not in season, and don't show up on the graph.

# -- 8. SAVE CLEAN DATA ----------------------------------------
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")