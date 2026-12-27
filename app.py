
import streamlit as st
import sqlite3
from datetime import date

# Page Configuration (Must be first Streamlit command)
st.set_page_config(
    page_title="Habit Tracker",
    page_icon="🎯",
    layout="wide"
)

# Database Connection
conn = sqlite3.connect(
    "habits.db",
    check_same_thread=False
)

cursor = conn.cursor()

# Create Database Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    completed INTEGER DEFAULT 0,
    habit_date TEXT NOT NULL
)
""")

conn.commit()

today = str(date.today())

# Application Title
st.title("🎯 My Habit Tracker")
st.write("Build good habits. Track your daily progress.")

st.divider()

# Add New Habit
st.subheader("➕ Add a New Habit")

with st.form("habit_form"):
    habit_name = st.text_input("Enter your habit")
    submitted = st.form_submit_button("Add Habit")

    if submitted:
        if habit_name.strip():
            cursor.execute(
                """
                INSERT INTO habits (name, completed, habit_date)
                VALUES (?, 0, ?)
                """,
                (habit_name.strip(), today)
            )

            conn.commit()

            st.success("Habit added successfully!")
            st.rerun()

        else:
            st.warning("Please enter a habit name.")

st.divider()

# Today's Habits
st.subheader("📋 Today's Habits")

cursor.execute(
    """
    SELECT id, name, completed
    FROM habits
    WHERE habit_date = ?
    """,
    (today,)
)

habits = cursor.fetchall()

# Calculate Progress
total = len(habits)
completed = sum(habit[2] for habit in habits)

# Display Metrics
col1, col2, col3 = st.columns(3)

col1.metric("Total Habits", total)
col2.metric("Completed", completed)
col3.metric("Remaining", total - completed)

# Display Habit List
if total > 0:

    st.progress(completed / total)

    st.write(
        f"Daily Progress: {completed}/{total} habits completed"
    )

    for habit_id, name, status in habits:

        checked = st.checkbox(
            name,
            value=bool(status),
            key=f"habit_{habit_id}"
        )

        if checked != bool(status):

            cursor.execute(
                """
                UPDATE habits
                SET completed = ?
                WHERE id = ?
                """,
                (int(checked), habit_id)
            )

            conn.commit()
            st.rerun()

    if completed == total:
        st.success(
            "🎉 Congratulations! All habits completed!"
        )

else:
    st.info(
        "No habits added yet. Add your first habit above!"
    )

st.divider()

# Footer
st.caption(
    "My Habit Tracker | Daily Habit Management Application"
)

conn.close()
