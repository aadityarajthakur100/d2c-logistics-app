import streamlit as st
import pandas as pd
import random

# Page configuration
st.set_page_config(page_title="D2C Micro-Fulfillment OS", page_icon="📦", layout="wide")

# --- SIMULATED DATABASE (In-Memory Session State) ---
if "godowns" not in st.session_state:
    st.session_state.godowns = [
        {"id": 1, "name": "Gupta Logistics", "city": "Jaipur", "total_sqft": 12000, "available_crates": 150, "price_per_crate": 12},
        {"id": 2, "name": "Balaji Warehousing", "city": "Indore", "total_sqft": 8000, "available_crates": 85, "price_per_crate": 15},
        {"id": 3, "name": "Vidhya Stores", "city": "Nagpur", "total_sqft": 18000, "available_crates": 300, "price_per_crate": 10},
    ]

if "inventory" not in st.session_state:
    st.session_state.inventory = [
        {"godown_id": 1, "sku": "D2C-Skincare-Serum", "brand": "GlowUp Co", "crates": 20},
        {"godown_id": 1, "sku": "D2C-Matte-Lipstick", "brand": "GlowUp Co", "crates": 15},
        {"godown_id": 2, "sku": "Eco-Bamboo-Toothbrush", "brand": "GreenLife", "crates": 40},
    ]

# --- APP HEADER ---
st.title("📦 D2C Micro-Fulfillment OS")
st.caption("Bridging Tier-2/3 Godowns with India's fastest growing D2C Brands")
st.markdown("---")

# --- USER PERSONA SELECTION ---
persona = st.sidebar.radio(
    "Choose Your Interface:",
    ("🏪 Godown Operator (WMS & Monetize)", "🚀 D2C Brand (Find Storage & Track)")
)

# ==========================================
# INTERFACE 1: GODOWN OPERATOR (Idea 37 & 31)
# ==========================================
if persona == "🏪 Godown Operator (WMS & Monetize)":
    st.header("Godown Operator Dashboard")
    
    # Select which godown is logging in
    godown_names = [g["name"] for g in st.session_state.godowns]
    selected_g_name = st.selectbox("Select Your Warehouse:", godown_names)
    current_godown = next(g for g in st.session_state.godowns if g["name"] == selected_g_name)
    
    # KPI metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Size", f"{current_godown['total_sqft']:,} Sq. Ft.")
    with col2:
        st.metric("Listed Available Capacity", f"{current_godown['available_crates']} Crates")
    with col3:
        st.metric("Earning Per Crate / Day", f"₹{current_godown['price_per_crate']}")
        
    st.markdown("---")
    
    # 1. Lightweight WMS Feature (Idea 37)
    st.subheader("📋 Lightweight Inventory Management")
    
    # Filter inventory for this specific godown
    g_inventory = [item for item in st.session_state.inventory if item["godown_id"] == current_godown["id"]]
    
    if g_inventory:
        df_inv = pd.DataFrame(g_inventory)
        st.dataframe(df_inv[["brand", "sku", "crates"]], use_container_width=True)
    else:
        st.info("No D2C stock currently stored here.")
        
    # Quick Action: Inward new stock
    with st.expander("➕ Inward New Stock (Paperless Entry)"):
        with st.form("inward_form"):
            brand_name = st.text_input("Brand Name", placeholder="e.g., BoldFit")
            sku_name = st.text_input("SKU/Product Name", placeholder="e.g., Whey Protein 1kg")
            crates_inward = st.number_input("Number of Crates", min_value=1, value=5)
            
            submit_inward = st.form_submit_button("Confirm Inward Receipt")
            if submit_inward and brand_name and sku_name:
                # Append to central storage
                st.session_state.inventory.append({
                    "godown_id": current_godown["id"],
                    "sku": sku_name,
                    "brand": brand_name,
                    "crates": crates_inward
                })
                # Deduct from available marketplace capacity
                current_godown["available_crates"] = max(0, current_godown["available_crates"] - crates_inward)
                st.success(f"Successfully digitally inventoried {crates_inward} crates for {brand_name}!")
                st.rerun()

    # 2. Marketplace Feature (Idea 31)
    st.markdown("---")
    st.subheader("💰 Monetize Empty Space (Airbnb for Godowns)")
    st.write("Adjust how many crates you want to open up for external D2C brands to rent out.")
    
    new_capacity = st.slider("Update Available Crates for Rent:", min_value=0, max_value=500, value=current_godown["available_crates"])
    new_price = st.slider("Set Daily Price per Crate (₹):", min_value=5, max_value=50, value=current_godown["price_per_crate"])
    
    if st.button("Update Marketplace Listing"):
        current_godown["available_crates"] = new_capacity
        current_godown["price_per_crate"] = new_price
        st.success("Marketplace listing successfully updated live!")

# ==========================================
# INTERFACE 2: D2C BRAND (Idea 31 & 36)
# ==========================================
else:
    st.header("🚀 D2C Brand Expansion Portal")
    st.write("Instantly launch micro-fulfillment hubs across Tier 2 & 3 markets without long-term leases.")
    
    # Search Engine
    st.subheader("🔍 Discover Micro-Fulfillment Spaces")
    search_city = st.selectbox("Select Target Expansion City:", ["All Cities", "Jaipur", "Indore", "Nagpur"])
    
    # Filter godowns
    if search_city == "All Cities":
        available_hubs = st.session_state.godowns
    else:
        available_hubs = [g for g in st.session_state.godowns if g["city"] == search_city]
        
    # Render available options dynamically
    for hub in available_hubs:
        with st.container():
            st.markdown(f"### {hub['name']} — {hub['city']}")
            c1, c2, c3 = st.columns(3)
            c1.write(f"📏 **Facility Size:** {hub['total_sqft']:,} Sq. Ft.")
            c2.write(f"📦 **Instant Space:** {hub['available_crates']} Crates available")
            c3.write(f"💳 **Pricing:** ₹{hub['price_per_crate']} / crate / day")
            
            # Action to allocate stock
            if hub['available_crates'] > 0:
                if st.button(f"Book Space at {hub['name']}", key=f"book_{hub['id']}"):
                    st.info(f"Booking module triggered. Integrates with shipping provider to dispatch stock to {hub['city']}.")
            else:
                st.error("Sold Out")
            st.markdown("---")

    # Global Stock Tracker for the Brand
    st.subheader("📊 Your Live Distributed Inventory")
    df_all_inv = pd.DataFrame(st.session_state.inventory)
    df_all_godowns = pd.DataFrame(st.session_state.godowns)
    
    # Merge datasets to show real locations to the brand
    if not df_all_inv.empty:
        merged_df = pd.merge(df_all_inv, df_all_godowns, left_on="godown_id", right_on="id")
        st.dataframe(merged_df[["brand", "sku", "name", "city", "crates"]].rename(columns={"name": "Warehouse / Godown"}), use_container_width=True)
    else:
        st.write("No active stock deployed.")