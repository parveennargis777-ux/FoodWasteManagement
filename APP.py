import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

st.set_page_config(
    page_title="Food Waste Management",
    page_icon="🥬",
    layout="wide"
)

st.title("🥬 Food Waste Prediction System")
st.subheader("Inventory Management and Data Analysis")
st.write("B.Voc Accounting and Finance - Second Year")

FILE = "food_data.csv"

# Sample food inventory
sample_data = pd.DataFrame({
    "Product": ["Tomato", "Potato", "Onion", "Spinach"],
    "Stock": [50, 80, 60, 20],
    "Daily_Sales": [10, 15, 8, 5],
    "Price": [30, 25, 35, 20],
    "Expiry_Days": [3, 10, 8, 2]
})

# Create data file automatically
if not os.path.exists(FILE):
    sample_data.to_csv(FILE, index=False)

df = pd.read_csv(FILE)

# Calculate inventory information
df["Predicted_Demand"] = df["Daily_Sales"] * 3

df["Excess_Stock"] = (
    df["Stock"] - df["Predicted_Demand"]
).clip(lower=0)

df["Stock_Value"] = df["Stock"] * df["Price"]

df["Excess_Value"] = (
    df["Excess_Stock"] * df["Price"]
)

df["Risk"] = df.apply(
    lambda x: "High"
    if x["Expiry_Days"] <= 2 and x["Excess_Stock"] > 0
    else "Medium"
    if x["Excess_Stock"] > 0
    else "Low",
    axis=1
)

# Sidebar menu
st.sidebar.title("Main Menu")

menu = st.sidebar.selectbox(
    "Choose Section",
    [
        "Dashboard",
        "Inventory Management",
        "Food Waste Prediction",
        "Data Analysis",
        "Financial Analysis"
    ]
)

# Dashboard
if menu == "Dashboard":

    st.header("Business Dashboard")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Products", len(df))
    c2.metric("Total Stock", f"{df['Stock'].sum()} kg")
    c3.metric("Inventory Value", f"₹{df['Stock_Value'].sum()}")

    st.subheader("Food Inventory")

    st.dataframe(df, use_container_width=True)

# Inventory Management
elif menu == "Inventory Management":

    st.header("Manage Food Inventory")

    st.dataframe(df, use_container_width=True)

    with st.form("add_product"):

        product = st.text_input("Product Name")
        stock = st.number_input("Stock (kg)", min_value=0.0)
        sales = st.number_input("Daily Sales (kg)", min_value=0.0)
        price = st.number_input("Purchase Price (₹)", min_value=0.0)
        expiry = st.number_input("Expiry Days", min_value=0)

        submit = st.form_submit_button("Add Product")

        if submit:

            if product.strip() == "":
                st.error("Please enter product name.")

            elif product.lower().strip() in df["Product"].str.lower().tolist():
                st.error("Product already exists.")

            else:

                new_row = pd.DataFrame([{
                    "Product": product.strip(),
                    "Stock": stock,
                    "Daily_Sales": sales,
                    "Price": price,
                    "Expiry_Days": expiry
                }])

                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(FILE, index=False)

                st.success("Product added successfully!")
                st.rerun()

# Food Waste Prediction
elif menu == "Food Waste Prediction":

    st.header("Food Waste Risk Prediction")

    st.info("This beginner version uses a three-day sales estimate.")

    st.dataframe(
        df[[
            "Product",
            "Stock",
            "Predicted_Demand",
            "Excess_Stock",
            "Expiry_Days",
            "Risk"
        ]],
        use_container_width=True
    )

    st.subheader("Potential Excess Stock")

    st.bar_chart(
        df.set_index("Product")["Excess_Stock"]
    )

# Data Analysis
elif menu == "Data Analysis":

    st.header("Food Inventory Data Analysis")

    st.subheader("Stock Analysis")

    st.bar_chart(
        df.set_index("Product")["Stock"]
    )

    st.subheader("Daily Sales Analysis")

    st.bar_chart(
        df.set_index("Product")["Daily_Sales"]
    )

    st.subheader("Potential Excess Stock Analysis")

    st.bar_chart(
        df.set_index("Product")["Excess_Stock"]
    )

    st.write("Total Products:", len(df))
    st.write("Total Stock:", df["Stock"].sum(), "kg")
    st.write("Total Daily Sales:", df["Daily_Sales"].sum(), "kg")

# Financial Analysis
elif menu == "Financial Analysis":

    st.header("Accounting and Financial Analysis")

    st.metric(
        "Total Inventory Purchase Value",
        f"₹{df['Stock_Value'].sum():,.2f}"
    )

    st.metric(
        "Potential Excess Stock Value",
        f"₹{df['Excess_Value'].sum():,.2f}"
    )

    st.dataframe(
        df[[
            "Product",
            "Stock",
            "Price",
            "Stock_Value",
            "Excess_Value"
        ]],
        use_container_width=True
    )

    st.info(
        "Potential excess stock value is not necessarily "
        "an actual financial loss."
    )

# Download report
st.divider()

st.subheader("Download Inventory Report")

report = df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download CSV Report",
    data=report,
    file_name="Food_Inventory_Report.csv",
    mime="text/csv"
)

st.caption("B.Voc Accounting and Finance College Project")