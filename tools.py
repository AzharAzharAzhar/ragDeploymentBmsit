
from langchain.tools import tool

from database import get_connection

from rag import (
    retrieve_documents,
    format_retrieved_context
)


# -----------------------------------
# TOOL 1: ACADEMIC KNOWLEDGE SEARCH
# -----------------------------------

@tool
def search_academic_knowledge(question: str) -> str:
    """
    Search academic PDF and text documents
    to answer student academic questions.
    """

    results = retrieve_documents(question, k=4)

    return format_retrieved_context(results)


# -----------------------------------
# TOOL 2: LEARNING RECOMMENDATION
# -----------------------------------

@tool
def recommend_learning_resources(
    learning_goal: str,
    current_level: str
) -> str:
    """
    Retrieve learning resources and learning paths
    based on the student's goal and current skill level.
    """

    query = f"""
    Recommend learning resources for:
    Learning goal: {learning_goal}
    Current skill level: {current_level}

    Find prerequisites, learning topics,
    courses, tutorials and practice resources.
    """

    results = retrieve_documents(query, k=5)

    return format_retrieved_context(results)


# -----------------------------------
# TOOL 3: COURSE SEARCH
# -----------------------------------

@tool
def search_courses(keyword: str) -> str:
    """
    Search available student courses using keywords.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT course_name, description, duration, min_cgpa
        FROM courses
        WHERE course_name LIKE ?
        OR description LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))

    results = cursor.fetchall()

    conn.close()

    if not results:
        return "No matching courses found."

    return "\n".join([
        f"""
        Course: {r[0]}
        Description: {r[1]}
        Duration: {r[2]}
        Minimum CGPA: {r[3]}
        """
        for r in results
    ])


# -----------------------------------
# TOOL 4: ELIGIBILITY CHECK
# -----------------------------------

@tool
def check_eligibility(
    course_name: str,
    branch: str,
    cgpa: float,
    backlogs: int
) -> str:
    """
    Validate student eligibility using course
    branch, CGPA and backlog criteria from SQLite.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT course_name, min_cgpa,
               allowed_branches, max_backlogs
        FROM courses
        WHERE course_name LIKE ?
    """, (f"%{course_name}%",))

    course = cursor.fetchone()
    conn.close()

    if not course:
        return "Course not found."

    name, minimum_cgpa, branches, maximum_backlogs = course

    allowed_branches = [
        b.strip().upper()
        for b in branches.split(",")
    ]

    student_branch = branch.strip().upper()

    reasons = []

    if student_branch not in allowed_branches:
        reasons.append("Branch is not allowed.")

    if cgpa < minimum_cgpa:
        reasons.append(
            f"Minimum CGPA required: {minimum_cgpa}"
        )

    if backlogs > maximum_backlogs:
        reasons.append(
            f"Maximum backlogs allowed: {maximum_backlogs}"
        )

    if reasons:
        return "NOT ELIGIBLE:\n" + "\n".join(reasons)

    return f"""
    ELIGIBLE

    Course: {name}
    Branch: {student_branch}
    CGPA: {cgpa}
    Backlogs: {backlogs}

    All eligibility conditions are satisfied.
    """


# -----------------------------------
# TOOL 5: SUPPORT TICKET CREATION
# -----------------------------------

@tool
def create_support_ticket(
    student_name: str,
    email: str,
    issue: str,
    confirmation: str
) -> str:
    """
    Create a support ticket only when the student
    explicitly confirms by typing CONFIRM.
    """

    if confirmation.strip().upper() != "CONFIRM":
        return (
            "Ticket NOT created. Ask the student to "
            "review the details and type CONFIRM."
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tickets (
            student_name,
            email,
            issue
        )
        VALUES (?, ?, ?)
    """, (student_name, email, issue))

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return f"""
    SUPPORT TICKET CREATED SUCCESSFULLY!

    Ticket ID: {ticket_id}
    Student: {student_name}
    Email: {email}
    Issue: {issue}
    Status: Open
    """
