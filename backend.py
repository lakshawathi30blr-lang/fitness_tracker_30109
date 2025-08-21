import psycopg2
from datetime import date

# Database connection details
DB_NAME = "fitness"
DB_USER = "postgres"
DB_PASS = "Laksha@2312"
DB_HOST = "localhost"
DB_PORT = "5433"

def get_db_connection():
    """Establishes and returns a connection to the PostgreSQL database."""
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT
    )
    return conn

# --- USER Profile CRUD Operations ---

def create_user(name, email, weight=None):
    """Creates a new user profile."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (user_name, email, weight_kg) VALUES (%s, %s, %s) RETURNING user_id;",
            (name, email, weight)
        )
        user_id = cur.fetchone()[0]
        conn.commit()
        return user_id
    except Exception as e:
        conn.rollback()
        print(f"Error creating user: {e}")
        return None
    finally:
        cur.close()
        conn.close()

def read_user(user_id):
    """Retrieves a user's profile."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM users WHERE user_id = %s;", (user_id,))
        user = cur.fetchone()
        return user
    except Exception as e:
        print(f"Error reading user: {e}")
        return None
    finally:
        cur.close()
        conn.close()

def update_user(user_id, name=None, email=None, weight=None):
    """Updates an existing user's profile."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        query_parts = []
        params = []
        if name is not None:
            query_parts.append("user_name = %s")
            params.append(name)
        if email is not None:
            query_parts.append("email = %s")
            params.append(email)
        if weight is not None:
            query_parts.append("weight_kg = %s")
            params.append(weight)

        if not query_parts:
            return False

        query = "UPDATE users SET " + ", ".join(query_parts) + " WHERE user_id = %s;"
        params.append(user_id)
        cur.execute(query, tuple(params))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error updating user: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def delete_user(user_id):
    """Deletes a user's profile and all associated data."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # Cascade delete is handled by the database foreign key constraints
        # Ensure to set up ON DELETE CASCADE on your foreign keys for this to work properly
        cur.execute("DELETE FROM users WHERE user_id = %s;", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error deleting user: {e}")
        return False
    finally:
        cur.close()
        conn.close()

# --- Workout and Exercise CRUD Operations ---

def create_workout(user_id, workout_date, duration_minutes):
    """Logs a new workout for a user."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO workouts (user_id, workout_date, duration_minutes) VALUES (%s, %s, %s) RETURNING workout_id;",
            (user_id, workout_date, duration_minutes)
        )
        workout_id = cur.fetchone()[0]
        conn.commit()
        return workout_id
    except Exception as e:
        conn.rollback()
        print(f"Error creating workout: {e}")
        return None
    finally:
        cur.close()
        conn.close()

def create_exercise(workout_id, exercise_name, sets=None, reps=None, weight=None):
    """Logs a new exercise for a specific workout."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO exercises (workout_id, exercise_name, sets, reps, weight_kg) VALUES (%s, %s, %s, %s, %s);",
            (workout_id, exercise_name, sets, reps, weight)
        )
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error creating exercise: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def read_workouts_by_user(user_id):
    """Retrieves all workouts for a given user."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM workouts WHERE user_id = %s ORDER BY workout_date DESC;", (user_id,))
        workouts = cur.fetchall()
        return workouts
    except Exception as e:
        print(f"Error reading workouts: {e}")
        return None
    finally:
        cur.close()
        conn.close()

# --- Friends and Leaderboard Operations ---

def add_friend(user_id, friend_id):
    """Adds a new friend connection."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO friends (user_id, friend_id) VALUES (%s, %s);",
            (user_id, friend_id)
        )
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error adding friend: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def remove_friend(user_id, friend_id):
    """Removes a friend connection."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "DELETE FROM friends WHERE (user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s);",
            (user_id, friend_id, friend_id, user_id)
        )
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error removing friend: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def get_friends_leaderboard(user_id):
    """Generates a leaderboard of friends based on total workout minutes in the current week."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT
                u.user_name,
                COALESCE(SUM(w.duration_minutes), 0) as total_minutes
            FROM
                users u
            LEFT JOIN
                workouts w ON u.user_id = w.user_id AND w.workout_date >= date_trunc('week', current_date)
            WHERE
                u.user_id = %s OR u.user_id IN (
                    SELECT friend_id FROM friends WHERE user_id = %s
                )
            GROUP BY
                u.user_name
            ORDER BY
                total_minutes DESC;
        """, (user_id, user_id))
        leaderboard = cur.fetchall()
        return leaderboard
    except Exception as e:
        print(f"Error fetching leaderboard: {e}")
        return None
    finally:
        cur.close()
        conn.close()

# --- Goal Setting CRUD Operations ---

def create_goal(user_id, description, target_value=None):
    """Sets a new personal fitness goal."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO goals (user_id, goal_description, target_value, is_completed) VALUES (%s, %s, %s, FALSE) RETURNING goal_id;",
            (user_id, description, target_value)
        )
        goal_id = cur.fetchone()[0]
        conn.commit()
        return goal_id
    except Exception as e:
        conn.rollback()
        print(f"Error setting goal: {e}")
        return None
    finally:
        cur.close()
        conn.close()

def read_goals_by_user(user_id):
    """Retrieves all goals for a given user."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM goals WHERE user_id = %s ORDER BY goal_id DESC;", (user_id,))
        goals = cur.fetchall()
        return goals
    except Exception as e:
        print(f"Error fetching goals: {e}")
        return None
    finally:
        cur.close()
        conn.close()

# --- Business Insights Functions ---

def get_business_insights():
    """Calculates and returns various business insights using aggregate functions."""
    conn = get_db_connection()
    cur = conn.cursor()
    insights = {}
    try:
        # Total number of workouts logged (COUNT)
        cur.execute("SELECT COUNT(*) FROM workouts;")
        insights['total_workouts'] = cur.fetchone()[0]

        # Total workout duration (SUM)
        cur.execute("SELECT SUM(duration_minutes) FROM workouts;")
        insights['total_duration'] = cur.fetchone()[0]

        # Average workout duration (AVG)
        cur.execute("SELECT AVG(duration_minutes) FROM workouts;")
        insights['avg_duration'] = cur.fetchone()[0]

        # Minimum workout duration (MIN)
        cur.execute("SELECT MIN(duration_minutes) FROM workouts;")
        insights['min_duration'] = cur.fetchone()[0]

        # Maximum workout duration (MAX)
        cur.execute("SELECT MAX(duration_minutes) FROM workouts;")
        insights['max_duration'] = cur.fetchone()[0]

        # Total number of registered users
        cur.execute("SELECT COUNT(*) FROM users;")
        insights['total_users'] = cur.fetchone()[0]
        
    except Exception as e:
        print(f"Error fetching business insights: {e}")
        insights = {}
    finally:
        cur.close()
        conn.close()
    return insights