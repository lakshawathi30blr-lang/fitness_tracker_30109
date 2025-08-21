import psycopg2
import streamlit as st

# Function to establish a database connection
def get_db_connection():
    try:
        conn = psycopg2.connect(
            dbname=st.secrets["db_credentials"]["marketing"],
            user=st.secrets["db_credentials"]["postgres"],
            password=st.secrets["db_credentials"]["Laksha@2312"],
            host=st.secrets["db_credentials"]["localhost"],
            port=st.secrets["db_credentials"]["5433"]
        )
        return conn
    except psycopg2.OperationalError as e:
        st.error(f"Error connecting to the database: {e}")
        return None

# CRUD Operations

def create_campaign(campaign_name, start_date, end_date, budget, target_audience):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO campaigns (campaign_name, start_date, end_date, budget, target_audience)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (campaign_name, start_date, end_date, budget, target_audience)
            )
            conn.commit()
            return True
        except psycopg2.Error as e:
            st.error(f"Database error during create: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()
    return False

def read_campaigns():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM campaigns ORDER BY campaign_id DESC")
            campaigns = cursor.fetchall()
            return campaigns
        except psycopg2.Error as e:
            st.error(f"Database error during read: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    return []

def update_campaign(campaign_id, campaign_name, start_date, end_date, budget, target_audience):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                UPDATE campaigns
                SET campaign_name = %s, start_date = %s, end_date = %s, budget = %s, target_audience = %s
                WHERE campaign_id = %s
                """,
                (campaign_name, start_date, end_date, budget, target_audience, campaign_id)
            )
            conn.commit()
            return True
        except psycopg2.Error as e:
            st.error(f"Database error during update: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()
    return False

def delete_campaign(campaign_id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM campaigns WHERE campaign_id = %s", (campaign_id,))
            conn.commit()
            return True
        except psycopg2.Error as e:
            st.error(f"Database error during delete: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()
    return False

# Business Insights Queries

def get_business_insights():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT
                    COUNT(campaign_id) AS total_campaigns,
                    SUM(budget) AS total_budget,
                    AVG(budget) AS avg_budget,
                    MAX(budget) AS max_budget,
                    MIN(budget) AS min_budget
                FROM campaigns
                """
            )
            insights = cursor.fetchone()
            return insights
        except psycopg2.Error as e:
            st.error(f"Database error getting insights: {e}")
            return (0, 0, 0, 0, 0)
        finally:
            cursor.close()
            conn.close()
    return (0, 0, 0, 0, 0)

def get_campaign_by_id(campaign_id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM campaigns WHERE campaign_id = %s", (campaign_id,))
            campaign = cursor.fetchone()
            return campaign
        except psycopg2.Error as e:
            st.error(f"Database error: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    return None