
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Customer Segmentation Dashboard")
st.caption("RFM Analysis and K-Means Clustering")
st.divider()

# ---------------------------------
# 2. UPLOAD CUSTOMER DATA
# ---------------------------------

st.sidebar.title("Dashboard Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload customer_segments.csv",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload your customer_segments.csv file.")
    st.stop()

df = pd.read_csv(uploaded_file)

# ---------------------------------
# 3. DATA VALIDATION
# ---------------------------------

required_columns = [
    "CustomerID",
    "Recency",
    "Frequency",
    "Monetary",
    "Cluster",
    "Segment"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

for col in ["Recency", "Frequency", "Monetary"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=required_columns)

if df.empty:
    st.error("No valid customer records found.")
    st.stop()

# ---------------------------------
# 4. SIDEBAR FILTER
# ---------------------------------

st.sidebar.subheader("Customer Segment Filter")

segments = sorted(df["Segment"].unique())

selected_segments = st.sidebar.multiselect(
    "Select Segments",
    options=segments,
    default=segments
)

filtered_df = df[
    df["Segment"].isin(selected_segments)
]

if filtered_df.empty:
    st.warning("No customers found for this filter.")
    st.stop()

# ---------------------------------
# 5. BUSINESS OVERVIEW
# ---------------------------------

st.header("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Customers",
    f"{len(filtered_df):,}"
)

col2.metric(
    "Total Revenue",
    f"£{filtered_df['Monetary'].sum():,.2f}"
)

col3.metric(
    "Average Frequency",
    f"{filtered_df['Frequency'].mean():.2f}"
)

col4.metric(
    "Average Recency",
    f"{filtered_df['Recency'].mean():.1f} days"
)

st.divider()

# ---------------------------------
# 6. CUSTOMER DISTRIBUTION
# ---------------------------------

st.header("Customer Distribution")

segment_counts = (
    filtered_df["Segment"]
    .value_counts()
    .reset_index()
)

segment_counts.columns = [
    "Segment", "Customer_Count"
]

fig1 = px.pie(
    segment_counts,
    names="Segment",
    values="Customer_Count",
    hole=0.4,
    title="Customer Distribution by Segment"
)

st.plotly_chart(fig1, use_container_width=True)

# ---------------------------------
# 7. REVENUE ANALYSIS
# ---------------------------------

st.header("Revenue Analysis")

revenue = (
    filtered_df.groupby("Segment")["Monetary"]
    .sum()
    .reset_index()
    .sort_values("Monetary", ascending=False)
)

fig2 = px.bar(
    revenue,
    x="Segment",
    y="Monetary",
    color="Segment",
    title="Revenue Contribution by Segment",
    labels={"Monetary": "Revenue (£)"}
)

st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------
# 8. RFM ANALYSIS
# ---------------------------------

st.header("RFM Customer Analysis")

fig3 = px.scatter(
    filtered_df,
    x="Frequency",
    y="Monetary",
    color="Segment",
    hover_data=["CustomerID", "Recency"],
    title="Frequency vs Monetary Value"
)

st.plotly_chart(fig3, use_container_width=True)

# ---------------------------------
# 9. SEGMENT SUMMARY
# ---------------------------------

st.header("Customer Segment Summary")

summary = (
    filtered_df.groupby("Segment")
    .agg(
        Customer_Count=("CustomerID", "count"),
        Avg_Recency=("Recency", "mean"),
        Avg_Frequency=("Frequency", "mean"),
        Avg_Monetary=("Monetary", "mean"),
        Total_Revenue=("Monetary", "sum")
    )
    .round(2)
    .reset_index()
)

st.dataframe(
    summary,
    use_container_width=True
)

# ---------------------------------
# 10. CUSTOMER EXPLORER
# ---------------------------------

st.header("Customer Explorer")

search_id = st.text_input("Search Customer ID")

customer_view = filtered_df.copy()

if search_id.strip():
    customer_view = customer_view[
        customer_view["CustomerID"].astype(str)
        .str.contains(search_id.strip(), na=False)
    ]

st.dataframe(
    customer_view,
    use_container_width=True
)

# ---------------------------------
# 11. DOWNLOAD CUSTOMER DATA
# ---------------------------------

csv_data = customer_view.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Customer Data",
    data=csv_data,
    file_name="filtered_customer_segments.csv",
    mime="text/csv"
)

st.caption("Customer Segmentation Project | Python, RFM, K-Means, Streamlit")
