# Import sqlite3 module.
# sqlite3 is Python's built-in library for working with SQLite databases.
# SQLite is a lightweight local database stored as a file.
import sqlite3


# Import datetime class from datetime module.
# datetime is used to get the current date and time.
# Here, it is used to store the timestamp of each chat message.
from datetime import datetime


# Import load_dotenv from python-dotenv.
# This loads environment variables from the .env file.
from dotenv import load_dotenv


# Import os module.
# os is used to read environment variables using os.getenv().
import os


# Load variables from the .env file.
# After this line, SQLITE_DB_PATH can be read using os.getenv().
load_dotenv()


# Read the SQLite database path from the .env file.
# Example in .env:
# SQLITE_DB_PATH=storage/sqlite/chat_history.db
DB_PATH = os.getenv("SQLITE_DB_PATH")


# Define a function to create the memory table.
# This function ensures the messages table exists before saving or reading chat history.
def create_memory_table():

    # Create a connection to the SQLite database.
    # If the database file does not exist, SQLite will create it automatically.
    connection = sqlite3.connect(DB_PATH)

    # Create a cursor object.
    # Cursor is used to execute SQL queries.
    cursor = connection.cursor()

    # Execute SQL query to create the messages table if it does not already exist.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (

            -- id is the primary key.
            -- INTEGER PRIMARY KEY AUTOINCREMENT means SQLite will auto-generate a unique number.
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            -- session_id stores the conversation/session identifier.
            -- Example: "leave_session", "auth_test"
            session_id TEXT,

            -- role stores who sent the message.
            -- Example values: "user" or "assistant"
            role TEXT,

            -- message stores the actual message content.
            message TEXT,

            -- timestamp stores the date and time when the message was saved.
            timestamp TEXT
        )
    """)

    # Save the table creation changes into the database.
    connection.commit()

    # Close the database connection.
    # This is important to free resources.
    connection.close()


# Define a function to save a message into SQLite.
# Parameters:
# session_id -> identifies the conversation
# role -> tells whether the message is from user or assistant
# message -> actual message text
def save_message(session_id: str, role: str, message: str):

    # Ensure the messages table exists before inserting data.
    create_memory_table()

    # Connect to the SQLite database.
    connection = sqlite3.connect(DB_PATH)

    # Create a cursor to execute SQL queries.
    cursor = connection.cursor()

    # Insert a new message into the messages table.
    # ? placeholders are used to safely pass values.
    # This prevents SQL injection.
    cursor.execute("""
        INSERT INTO messages (session_id, role, message, timestamp)
        VALUES (?, ?, ?, ?)
    """, (

        # Store the session ID.
        session_id,

        # Store the role: user or assistant.
        role,

        # Store the actual message.
        message,

        # Store current timestamp in ISO format.
        # Example: 2026-06-04T10:30:25.123456
        datetime.now().isoformat()
    ))

    # Commit means save the inserted message permanently.
    connection.commit()

    # Close database connection.
    connection.close()


# Define a function to get chat history for a specific session.
# Parameter:
# session_id -> the session whose history we want to fetch
def get_history(session_id: str):

    # Ensure the messages table exists before reading data.
    create_memory_table()

    # Connect to SQLite database.
    connection = sqlite3.connect(DB_PATH)

    # Create cursor to run SELECT query.
    cursor = connection.cursor()

    # Select role, message, and timestamp from messages table.
    # WHERE session_id = ? filters messages for only one session.
    # ORDER BY id ASC returns messages in original conversation order.
    cursor.execute("""
        SELECT role, message, timestamp
        FROM messages
        WHERE session_id = ?
        ORDER BY id ASC
    """, (

        # Pass session_id safely into the SQL query.
        session_id,
    ))

    # Fetch all matching rows from the database.
    # Each row looks like:
    # ("user", "What is leave policy?", "2026-06-04T10:30:25")
    rows = cursor.fetchall()

    # Close database connection after reading.
    connection.close()

    # Create an empty list to store formatted chat history.
    history = []

    # Loop through all rows fetched from database.
    for row in rows:

        # Convert each database row into a dictionary.
        # row[0] = role
        # row[1] = message
        # row[2] = timestamp
        history.append({
            "role": row[0],
            "message": row[1],
            "timestamp": row[2]
        })

    # Return the formatted history list.
    return history


# Define a function to get all chat sessions.
# This is useful for the GET /sessions endpoint.
def get_all_sessions():

    # Ensure the messages table exists before reading sessions.
    create_memory_table()

    # Connect to SQLite database.
    connection = sqlite3.connect(DB_PATH)

    # Create cursor to execute SQL query.
    cursor = connection.cursor()

    # Get session summary data from messages table.
    #
    # session_id:
    #   Groups messages by conversation.
    #
    # COUNT(*) as total_messages:
    #   Counts total messages in each session.
    #
    # MAX(timestamp) as last_message_time:
    #   Gets the latest message time for each session.
    #
    # GROUP BY session_id:
    #   Combines messages belonging to the same session.
    #
    # ORDER BY last_message_time DESC:
    #   Shows the latest active session first.
    cursor.execute("""
        SELECT session_id, COUNT(*) as total_messages, MAX(timestamp) as last_message_time
        FROM messages
        GROUP BY session_id
        ORDER BY last_message_time DESC
    """)

    # Fetch all session summary rows.
    rows = cursor.fetchall()

    # Close database connection.
    connection.close()

    # Create an empty list to store session dictionaries.
    sessions = []

    # Loop through all session rows.
    for row in rows:

        # Convert each row into dictionary format.
        # row[0] = session_id
        # row[1] = total_messages
        # row[2] = last_message_time
        sessions.append({
            "session_id": row[0],
            "total_messages": row[1],
            "last_message_time": row[2]
        })

    # Return all session details.
    return sessions


# Define a function to delete history for a specific session.
# Parameter:
# session_id -> the session whose messages should be deleted
def delete_session_history(session_id: str):

    # Ensure the messages table exists before deleting.
    create_memory_table()

    # Connect to SQLite database.
    connection = sqlite3.connect(DB_PATH)

    # Create cursor to run DELETE query.
    cursor = connection.cursor()

    # Delete messages from the messages table for the given session_id.
    # WHERE session_id = ? ensures only that session's messages are deleted.
    cursor.execute("""
        DELETE FROM messages
        WHERE session_id = ?
    """, (

        # Pass session_id safely into the query.
        session_id,
    ))

    # cursor.rowcount gives how many rows were deleted.
    deleted_count = cursor.rowcount

    # Commit deletion changes.
    connection.commit()

    # Close database connection.
    connection.close()

    # Return deletion response.
    return {
        "status": "success",
        "session_id": session_id,
        "deleted_messages": deleted_count
    }


# Define a function to clear all chat history.
# This deletes every message from the messages table.
def clear_all_history():

    # Ensure the messages table exists before deleting all data.
    create_memory_table()

    # Connect to SQLite database.
    connection = sqlite3.connect(DB_PATH)

    # Create cursor to execute DELETE query.
    cursor = connection.cursor()

    # Delete all rows from the messages table.
    # No WHERE condition means all messages will be deleted.
    cursor.execute("DELETE FROM messages")

    # Get number of deleted rows.
    deleted_count = cursor.rowcount

    # Commit deletion changes.
    connection.commit()

    # Close database connection.
    connection.close()

    # Return response showing how many messages were deleted.
    return {
        "status": "success",
        "deleted_messages": deleted_count
    }