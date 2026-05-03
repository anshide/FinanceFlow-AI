import streamlit as st
import cv2
import numpy as np
from PIL import Image
from dotenv import load_dotenv
import pandas as pd

from utils.preprocessing import preprocess_image
from utils.llm_parser import extract_bill_data
from database import create_table, insert_bill, get_all_bills

# Load environment variables
load_dotenv()
create_table()

# Page config
st.set_page_config(page_title="AI Bill Scanner", layout="wide")

st.title("🧾 AI Bill Scanner & Finance Manager")

# Create Tabs for the UI
tab1, tab2 = st.tabs(["📤 Scan New Bill", "📊 Analytics Dashboard"])

with tab1:
    st.markdown("Upload a receipt or bill to automatically extract data using Gemini 2.5 Flash.")
    # Upload file
    uploaded_file = st.file_uploader("Upload a bill image", type=["jpg", "png", "jpeg"])
    
    if uploaded_file is not None:
        # Convert to OpenCV format
        image = Image.open(uploaded_file)
        if image.mode != "RGB":
            image = image.convert("RGB")
        image_np = np.array(image)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Original Image")
            st.image(image_np, use_container_width=True)
    
        with st.spinner("Processing image and extracting data..."):
            processed = preprocess_image(image_np)
            
            with col2:
                st.subheader("Processed Image (Ready for AI)")
                st.image(processed, use_container_width=True)
    
            extracted_data = extract_bill_data(processed)
            
            st.divider()
            st.subheader("🤖 AI Extracted Information")
            
            if "error" in extracted_data:
                st.error(f"Error extracting data: {extracted_data['error']}")
            else:
                if st.button("Save Bill"):
                    raw_amount = str(extracted_data.get("total_amount", "0"))
                    clean_amount = "".join(c for c in raw_amount if c.isdigit() or c == '.')
                    try:
                        amt = float(clean_amount) if clean_amount else 0.0
                    except ValueError:
                        amt = 0.0
                        
                    insert_bill(
                        vendor=extracted_data.get("vendor_name", "Unknown"),
                        date=extracted_data.get("date", "Unknown"),
                        amount=amt,
                        category=extracted_data.get("category", "Uncategorized"),
                        raw_text=str(extracted_data)
                    )
                    st.success("Bill saved successfully! Go to the Analytics Dashboard tab to see it.")
                    
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("🏪 Vendor", extracted_data.get("vendor_name", "N/A"))
                m2.metric("📅 Date", extracted_data.get("date", "N/A"))
                m3.metric("💰 Amount", str(extracted_data.get("total_amount", "N/A")))
                m4.metric("🏷️ Category", extracted_data.get("category", "N/A"))
                
                st.markdown("### Raw JSON Data")
                st.json(extracted_data)

with tab2:
    st.header("📊 Spending Analytics")
    
    # Fetch all data from sqlite
    bills = get_all_bills()
    
    if not bills:
        st.info("No bills saved yet. Go scan some bills in the first tab to see analytics!")
    else:
        # Convert list of dictionaries to pandas DataFrame
        df = pd.DataFrame(bills)
        
        # --- Data Cleaning ---
        # Parse the 'date' column into datetime objects. errors='coerce' ignores bad formats.
        # We assume standard dayfirst or monthfirst based on common formats, but Pandas is quite smart.
        df['parsed_date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Create Month and Year columns
        df['Month'] = df['parsed_date'].dt.strftime('%b %Y') # e.g., "Jan 2023"
        df['Year'] = df['parsed_date'].dt.year
        
        # --- 1. Overview Metrics ---
        total_spent = df['amount'].sum()
        total_bills = len(df)
        
        st.subheader("Overview")
        m1, m2, m3 = st.columns(3)
        # Assuming currency is primarily numerical, adding a generic symbol or leaving it bare
        m1.metric("Total Spent", f"₹ {total_spent:,.2f}")
        m2.metric("Total Bills Scanned", total_bills)
        
        # --- 2. Charts Row 1 ---
        st.divider()
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("Category-wise Expense")
            cat_df = df.groupby('category')['amount'].sum().reset_index()
            st.bar_chart(cat_df, x='category', y='amount')
            
        with col_chart2:
            st.subheader("Month-wise Expense")
            # Drop invalid dates for time series
            time_df = df.dropna(subset=['parsed_date']).copy()
            if not time_df.empty:
                # Group by strict Year-Month (YYYY-MM) so the chart sorts chronologically
                time_df['YearMonth'] = time_df['parsed_date'].dt.to_period('M').astype(str)
                month_df = time_df.groupby('YearMonth')['amount'].sum().reset_index()
                month_df = month_df.sort_values(by='YearMonth')
                st.line_chart(month_df, x='YearMonth', y='amount')
            else:
                st.info("Not enough valid date data to show monthly trends.")
                
        # --- 3. Charts Row 2 ---
        st.divider()
        col_chart3, col_chart4 = st.columns(2)
        
        with col_chart3:
            st.subheader("Year-wise Expense")
            if not time_df.empty:
                year_df = time_df.groupby('Year')['amount'].sum().reset_index()
                # Convert year to string so it displays as discrete labels, not a continuous number axis
                year_df['Year'] = year_df['Year'].astype(int).astype(str)
                st.bar_chart(year_df, x='Year', y='amount')
            else:
                st.info("No valid date data for yearly chart.")
                
        with col_chart4:
            st.subheader("Top Vendors")
            vendor_df = df.groupby('vendor')['amount'].sum().reset_index()
            # Get top 5 vendors by amount
            vendor_df = vendor_df.sort_values(by='amount', ascending=False).head(5)
            st.bar_chart(vendor_df, x='vendor', y='amount')
            
        # --- 4. Data Table ---
        st.divider()
        st.subheader("📜 Full Bill History")
        # Select specific columns to show cleanly
        display_df = df[['id', 'vendor', 'date', 'amount', 'category']]
        st.dataframe(display_df, use_container_width=True, hide_index=True)