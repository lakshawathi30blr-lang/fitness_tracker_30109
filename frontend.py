import streamlit as st
import pandas as pd
from backend import (
    create_campaign, read_campaigns, update_campaign, delete_campaign,
    get_business_insights, get_campaign_by_id
)

st.title("📊 Marketing Campaign Management")
st.markdown("A simple CRUD application to manage marketing campaigns and view key insights.")

# Create tabs for different functionalities
tab1, tab2, tab3 = st.tabs(["Dashboard", "Manage Campaigns", "Business Insights"])

# Tab 1: Dashboard
with tab1:
    st.header("Campaign Dashboard")
    insights = get_business_insights()
    total_campaigns, total_budget, avg_budget, max_budget, min_budget = insights
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(label="Total Campaigns", value=f"{total_campaigns}")
    with col2:
        st.metric(label="Total Budget", value=f"${total_budget:,.2f}" if total_budget else "$0.00")
    with col3:
        st.metric(label="Average Budget", value=f"${avg_budget:,.2f}" if avg_budget else "$0.00")
    with col4:
        st.metric(label="Highest Budget", value=f"${max_budget:,.2f}" if max_budget else "$0.00")
    with col5:
        st.metric(label="Lowest Budget", value=f"${min_budget:,.2f}" if min_budget else "$0.00")
    
    st.subheader("All Campaigns")
    campaigns = read_campaigns()
    if campaigns:
        df = pd.DataFrame(
            campaigns,
            columns=["ID", "Name", "Start Date", "End Date", "Budget", "Target Audience"]
        )
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No campaigns found in the database.")

# Tab 2: Manage Campaigns (CRUD)
with tab2:
    st.header("Campaign Management")
    
    # Selection for CRUD operation
    operation = st.radio(
        "Select an operation:",
        ["Create", "Update", "Delete"]
    )

    if operation == "Create":
        st.subheader("Create a New Campaign")
        with st.form("create_form", clear_on_submit=True):
            name = st.text_input("Campaign Name", max_chars=255)
            start_date = st.date_input("Start Date")
            end_date = st.date_input("End Date")
            budget = st.number_input("Budget ($)", min_value=0.00, format="%.2f")
            audience = st.text_input("Target Audience", max_chars=255)
            submitted = st.form_submit_button("Create Campaign")
            
            if submitted:
                if name and budget:
                    if create_campaign(name, start_date, end_date, budget, audience):
                        st.success("Campaign created successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to create campaign. Please check the logs.")
                else:
                    st.warning("Please fill in the Campaign Name and Budget.")
    
    elif operation == "Update":
        st.subheader("Update an Existing Campaign")
        campaigns = read_campaigns()
        campaign_ids = [c[0] for c in campaigns]
        
        if not campaign_ids:
            st.warning("No campaigns available to update.")
        else:
            selected_id = st.selectbox("Select Campaign ID to Update", campaign_ids)
            if selected_id:
                campaign_data = get_campaign_by_id(selected_id)
                if campaign_data:
                    with st.form("update_form"):
                        upd_name = st.text_input("Campaign Name", value=campaign_data[1])
                        upd_start_date = st.date_input("Start Date", value=campaign_data[2])
                        upd_end_date = st.date_input("End Date", value=campaign_data[3])
                        upd_budget = st.number_input("Budget ($)", value=float(campaign_data[4]), format="%.2f")
                        upd_audience = st.text_input("Target Audience", value=campaign_data[5])
                        update_submitted = st.form_submit_button("Update Campaign")
                        
                        if update_submitted:
                            if upd_name and upd_budget:
                                if update_campaign(selected_id, upd_name, upd_start_date, upd_end_date, upd_budget, upd_audience):
                                    st.success("Campaign updated successfully!")
                                    st.rerun()
                                else:
                                    st.error("Failed to update campaign.")
                            else:
                                st.warning("Please fill in the Campaign Name and Budget.")
    
    elif operation == "Delete":
        st.subheader("Delete a Campaign")
        campaigns = read_campaigns()
        campaign_ids = [c[0] for c in campaigns]
        
        if not campaign_ids:
            st.warning("No campaigns available to delete.")
        else:
            selected_id = st.selectbox("Select Campaign ID to Delete", campaign_ids)
            if st.button("Delete Campaign", help="This action is irreversible"):
                if delete_campaign(selected_id):
                    st.success("Campaign deleted successfully!")
                    st.rerun()
                else:
                    st.error("Failed to delete campaign.")

# Tab 3: Business Insights (Read)
with tab3:
    st.header("Business Insights")
    st.write("A detailed breakdown of campaign performance metrics.")
    insights = get_business_insights()
    total_campaigns, total_budget, avg_budget, max_budget, min_budget = insights

    # Using columns for better layout
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Campaigns", value=f"{total_campaigns}")
        st.metric(label="Lowest Budget", value=f"${min_budget:,.2f}" if min_budget else "$0.00")
    with col2:
        st.metric(label="Total Budget", value=f"${total_budget:,.2f}" if total_budget else "$0.00")
    with col3:
        st.metric(label="Average Budget", value=f"${avg_budget:,.2f}" if avg_budget else "$0.00")
        st.metric(label="Highest Budget", value=f"${max_budget:,.2f}" if max_budget else "$0.00")

    # Displaying charts for better visualization
    st.subheader("Budget Distribution")
    campaigns = read_campaigns()
    if campaigns:
        df = pd.DataFrame(campaigns, columns=["ID", "Name", "Start Date", "End Date", "Budget", "Target Audience"])
        df['Budget'] = pd.to_numeric(df['Budget'])
        st.bar_chart(df.set_index('Name')['Budget'])
    else:
        st.info("No data to display insights.")