
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(BASE_DIR, "student.db")


def get_connection():

    return sqlite3.connect(DB_NAME)


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT,
            description TEXT,
            duration TEXT,
            min_cgpa REAL,
            allowed_branches TEXT,
            max_backlogs INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            email TEXT,
            issue TEXT,
            status TEXT DEFAULT 'Open'
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM courses")

    if cursor.fetchone()[0] == 0:

        courses = [
            (
                "Python Programming",
                "Python fundamentals and advanced programming",
                "6 Weeks",
                6.0,
                "CSE,ISE,AIML,ECE",
                5
            ),
            (
                "Java Full Stack Development",
                "Java, Spring Boot, React and MySQL",
                "12 Weeks",
                6.5,
                "CSE,ISE,AIML",
                2
            ),
            (
                "Artificial Intelligence",
                "Machine Learning, Deep Learning and GenAI",
                "10 Weeks",
                7.0,
                "CSE,ISE,AIML,ECE",
                1
            ),
            (
                "Data Analytics",
                "Python, SQL, Power BI and Statistics",
                "8 Weeks",
                6.0,
                "CSE,ISE,AIML,ECE,EEE",
                5
            )
        ]

        cursor.executemany("""
            INSERT INTO courses (
                course_name,
                description,
                duration,
                min_cgpa,
                allowed_branches,
                max_backlogs
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, courses)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
    print("CampusIQ database initialized!")
