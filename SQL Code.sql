-- User table
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    user_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    weight_kg DECIMAL
);

-- Friends table to store connections
CREATE TABLE friends (
    user_id INT REFERENCES users(user_id),
    friend_id INT REFERENCES users(user_id),
    PRIMARY KEY (user_id, friend_id),
    CHECK (user_id != friend_id)
);

-- Workouts table
CREATE TABLE workouts (
    workout_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id),
    workout_date DATE NOT NULL,
    duration_minutes INT NOT NULL
);

-- Exercises table
CREATE TABLE exercises (
    exercise_id SERIAL PRIMARY KEY,
    workout_id INT REFERENCES workouts(workout_id),
    exercise_name VARCHAR(255) NOT NULL,
    sets INT,
    reps INT,
    weight_kg DECIMAL
);

-- Goals table
CREATE TABLE goals (
    goal_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id),
    goal_description TEXT NOT NULL,
    target_value DECIMAL,
    current_value DECIMAL,
    is_completed BOOLEAN DEFAULT FALSE
);
