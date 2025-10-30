import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import numpy as np

# ---------------------- LOAD DATA ----------------------
df = pd.read_excel("supermarket_sales.xlsx", usecols="B:R", skiprows=3)

@st.cache_data
def get_data_from_excel():
    df["Hour"] = pd.to_datetime(df["Time"], format="%H:%M:%S").dt.hour
    return df

# ---------------------- FIX DATE FORMAT ----------------------
def fix_excel_dates(value):
    if isinstance(value, pd.Timestamp):
        return value
    elif isinstance(value, (int, float)):
        return pd.to_datetime('1899-12-30') + pd.to_timedelta(value, unit='D')
    else:
        try:
            return pd.to_datetime(value)
        except:
            return np.nan

df['Date'] = df['Date'].apply(fix_excel_dates)

# ---------------------- STREAMLIT PAGE SETUP ----------------------
st.set_page_config(page_title="My Dashboard", layout="wide")

df = get_data_from_excel()

# ---------------------- SIDEBAR FILTERS ----------------------
st.sidebar.header("Filter Options")
city = st.sidebar.multiselect(
    "Select Cities:",
    options=df["City"].unique(),
    default=df["City"][0]
)
cstype = st.sidebar.multiselect(
    "Select Customer type:",
    options=df["Customer type"].unique(),
    default=df["Customer type"][0]
)
gnd = st.sidebar.multiselect(
    "Select Gender:",
    options=df["Gender"].unique(),
    default=df["Gender"][0]
)

# ---------------------- FILTERED DATA ----------------------
df_selection = df.query("City == @city & `Customer type` == @cstype & Gender == @gnd")

# ---------------------- KPI SECTION ----------------------
st.title(":bar_chart: Sales Dashboard")

total_sales = int(df_selection["Total"].sum())
avg_rating = round(df_selection["Rating"].mean(), 1)
star_rating = ":star:" * int(avg_rating)
avg_sale_per_rec = int(df_selection["Total"].mean())

left_col, mid_col, right_col = st.columns(3)
with left_col:
    st.write("**Total Sales**")
    st.write(f"US ${total_sales}")

with mid_col:
    st.write("**Average Rating**")
    st.write(f"{avg_rating}/10 {star_rating}")

with right_col:
    st.write("**Average Sale Per Transaction**")
    st.write(f"US ${avg_sale_per_rec}")

st.write("""----""")

# ---------------------- CHARTS SECTION ----------------------
col1, col2 = st.columns(2)

with col1:
    sales_by_productline = df_selection.groupby("Product line")["Total"].sum()
    fig, axs = plt.subplots()
    plt.pie(
        sales_by_productline,
        labels=sales_by_productline.index,
        autopct="%.2f%%"
    )
    axs.set_title("Sales by Product Line")
    st.pyplot(fig, use_container_width=True)

with col2:
    sales_by_hour = df_selection.groupby("Hour")[["Total"]].sum()
    fig1, axs1 = plt.subplots()
    sns.barplot(data=sales_by_hour, x=sales_by_hour.index, y="Total", ax=axs1)
    axs1.set_title("Sales by Hour")
    st.pyplot(fig1, use_container_width=True)

st.write("""----""")

# ---------------------- CROSSTAB HEATMAP TABLE ----------------------
dt = pd.crosstab(
    index=df_selection["Payment"],
    columns=df_selection["Product line"],
    values=df_selection["Total"],
    aggfunc='sum'
)

st.write("### Total Sales by Payment Method and Product Line")
st.write(dt)
