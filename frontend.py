import streamlit as st
import pandas as pd
from datetime import date
from backend import (
    create_user, read_user, update_user, delete_user,
    create_workout, create_exercise, read_workouts_by_user,
    add_friend, remove_friend, get_friends_leaderboard,
    create_goal, read_goals_by_user,
    get_business_insights
)

# Set the page configuration
st.set_page_config(page_title="Personal Fitness Tracker", layout="wide")

# Session state to manage current user
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

def main():
    """Main function to run the Streamlit application."""
    st.title("💪 Personal Fitness Tracker")
    st.write("Track your workouts, set goals, and compete with friends!")

    # --- User Authentication and Profile Management ---
    st.sidebar.header("User Management")
    user_id_input = st.sidebar.number_input("Enter your User ID", min_value=1, step=1)
    if st.sidebar.button("Login"):
        user = read_user(user_id_input)
        if user:
            st.session_state.current_user = user
            st.sidebar.success(f"Logged in as {user[1]}!")
        else:
            st.sidebar.error("User not found.")

    if st.session_state.current_user:
        current_user_id = st.session_state.current_user[0]
        st.sidebar.write(f"Logged in as: **{st.session_state.current_user[1]}**")

        st.sidebar.subheader("Update Profile")
        new_name = st.sidebar.text_input("New Name", value=st.session_state.current_user[1])
        new_email = st.sidebar.text_input("New Email", value=st.session_state.current_user[2])
        new_weight = st.sidebar.number_input("New Weight (kg)", value=st.session_state.current_user[3] if st.session_state.current_user[3] else 0.0)

        if st.sidebar.button("Update Profile"):
            if update_user(current_user_id, new_name, new_email, new_weight):
                st.sidebar.success("Profile updated successfully!")
                st.session_state.current_user = read_user(current_user_id)  # Refresh user data
            else:
                st.sidebar.error("Failed to update profile.")
        
        st.sidebar.subheader("Add/Remove Friends")
        friend_id = st.sidebar.number_input("Enter Friend's User ID", min_value=1, key="friend_id_input")
        col1, col2 = st.sidebar.columns(2)
        if col1.button("Add Friend"):
            if add_friend(current_user_id, friend_id):
                st.sidebar.success("Friend added!")
            else:
                st.sidebar.error("Failed to add friend.")
        if col2.button("Remove Friend"):
            if remove_friend(current_user_id, friend_id):
                st.sidebar.success("Friend removed!")
            else:
                st.sidebar.error("Failed to remove friend.")

        # --- Main Application Sections ---
        st.subheader("Dashboard")
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Log Workout", "Workout History", "Leaderboard", "Goals", "Business Insights"])

        with tab1:
            st.header("📝 Log a New Workout")
            workout_date = st.date_input("Date", date.today())
            duration = st.number_input("Duration (minutes)", min_value=1)
            
            if st.button("Log Workout"):
                workout_id = create_workout(current_user_id, workout_date, duration)
                if workout_id:
                    st.session_state.workout_id = workout_id
                    st.success(f"Workout logged successfully! Workout ID: {workout_id}")
                else:
                    st.error("Failed to log workout.")

            if 'workout_id' in st.session_state:
                st.subheader("Add Exercises to this Workout")
                with st.form("exercise_form", clear_on_submit=True):
                    exercise_name = st.text_input("Exercise Name")
                    sets = st.number_input("Sets", min_value=1)
                    reps = st.number_input("Reps", min_value=1)
                    weight = st.number_input("Weight (kg)", min_value=0.0)
                    submitted = st.form_submit_button("Add Exercise")
                    if submitted:
                        if create_exercise(st.session_state.workout_id, exercise_name, sets, reps, weight):
                            st.success("Exercise added!")
                        else:
                            st.error("Failed to add exercise.")
        
        with tab2:
            st.header("⏳ Workout History")
            workouts = read_workouts_by_user(current_user_id)
            if workouts:
                df = pd.DataFrame(workouts, columns=["Workout ID", "User ID", "Date", "Duration (mins)"])
                st.dataframe(df)
            else:
                st.info("No workouts logged yet.")

        with tab3:
            st.header("🏆 Friends Leaderboard")
            st.write("Ranking based on total workout minutes this week.")
            leaderboard = get_friends_leaderboard(current_user_id)
            if leaderboard:
                df = pd.DataFrame(leaderboard, columns=["User", "Total Minutes This Week"])
                df.index = df.index + 1
                st.table(df)
            else:
                st.info("No leaderboard data available.")
        
        with tab4:
            st.header("🎯 My Goals")
            st.subheader("Set a New Goal")
            goal_description = st.text_area("Goal Description")
            target_value = st.number_input("Target Value (Optional)")
            if st.button("Set Goal"):
                if create_goal(current_user_id, goal_description, target_value):
                    st.success("Goal set successfully!")
                else:
                    st.error("Failed to set goal.")

            st.subheader("Current Goals")
            goals = read_goals_by_user(current_user_id)
            if goals:
                df_goals = pd.DataFrame(goals, columns=["Goal ID", "User ID", "Description", "Target", "Current", "Completed"])
                st.dataframe(df_goals)
            else:
                st.info("No goals set yet.")

        with tab5:
            st.header("📈 Business Insights")
            insights = get_business_insights()
            if insights:
                st.write("A look at the overall platform statistics.")
                st.metric("Total Workouts Logged", insights.get('total_workouts'))
                st.metric("Total Duration of All Workouts", f"{insights.get('total_duration', 0)} minutes")
                st.metric("Average Workout Duration", f"{insights.get('avg_duration', 0.0):.2f} minutes")
                st.metric("Shortest Workout", f"{insights.get('min_duration', 0)} minutes")
                st.metric("Longest Workout", f"{insights.get('max_duration', 0)} minutes")
                st.metric("Total Registered Users", insights.get('total_users'))
            else:
                st.error("Failed to retrieve business insights.")

    else:
        st.warning("Please log in or create a user profile to proceed.")
        st.subheader("Create a New User")
        with st.form("new_user_form", clear_on_submit=True):
            new_name = st.text_input("Name")
            new_email = st.text_input("Email")
            new_weight = st.number_input("Weight (kg)", min_value=0.0)
            create_user_button = st.form_submit_button("Create User")
            if create_user_button:
                if new_name and new_email:
                    user_id = create_user(new_name, new_email, new_weight)
                    if user_id:
                        st.success(f"User created successfully! Your User ID is **{user_id}**. Please remember this to log in.")
                    else:
                        st.error("Failed to create user. Email may already be in use.")
                else:
                    st.error("Name and Email are required.")

if __name__ == "__main__":
    main()