import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()

def get_connection():
    conn = psycopg2.connect(
        os.environ["DATABASE_URL"]
    )
    return conn

# Example usage
def test_connection():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT version();")
        print(cur.fetchone())
        cur.close()
        conn.close()
        print("Connection successful!")
    except Exception as e:
        print("Connection failed:", e)

def print_students_table_columns():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'students';")
        columns = [row[0] for row in cur.fetchall()]
        print("students table columns:", columns)
        cur.close()
        conn.close()
    except Exception as e:
        print("Failed to fetch columns:", e)

def get_student_profile_by_id(student_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM students WHERE id = %s AND active_or_archive IS TRUE AND deleted_at IS NULL", (student_id,))
        row = cur.fetchone()
        if row:
            # Fetch column names dynamically
            colnames = [desc[0] for desc in cur.description]
            student = dict(zip(colnames, row))
        else:
            student = None
        cur.close()
        conn.close()
        return student
    except Exception as e:
        print("Failed to fetch student profile:", e)
        return None

# Define required fields for student profile (edit as required for your schema)
REQUIRED_FIELDS = [
    'id', 'first_name', 'last_name', 'email_address', 'date_of_birth', # add others that your students table includes
]

def get_missing_fields(student_profile):
    if not student_profile:
        return []  # No profile, so nothing to check
    # List technical/auto fields to ignore from missing report
    skip_fields = {'id', 'created_at', 'updated_at', 'deleted_at'}
    missing = [field for field, value in student_profile.items() if value is None and field not in skip_fields]
    return missing

def get_some_student_ids(limit=5):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(f"SELECT id FROM students LIMIT %s;", (limit,))
        ids = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
        return ids
    except Exception as e:
        print("Failed to fetch student ids:", e)
        return []

if __name__ == "__main__":
    test_connection()
    print_students_table_columns()
