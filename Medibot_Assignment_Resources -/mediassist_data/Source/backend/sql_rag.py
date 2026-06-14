"""
sql_rag.py

Component 4: SQL RAG

Flow:
------
Question
    ↓
Generate SQL using LLM
    ↓
Clean SQL
    ↓
Validate SQL
    ↓
Execute SQL
    ↓
Generate Natural Language Answer

Only Roles:
    - billing_executive
    - admin
"""

import re
import sqlite3
from pathlib import Path

from llm import llm


# =====================================================
# CONFIG
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data"/"mediassist_data" /"db" / "mediassist.db"

print(f"Database Path: {DB_PATH}")
ALLOWED_SQL_ROLES = {
    "billing_executive",
    "admin"
}


# =====================================================
# SCHEMA
# =====================================================

DATABASE_SCHEMA = """
TABLE claims
(
claim_id TEXT,
patient_id TEXT,
patient_name TEXT,
department TEXT,
claim_type TEXT,
diagnosis_code TEXT,
insurer TEXT,
claimed_amount REAL,
approved_amount REAL,
status TEXT,
submitted_date TEXT,
resolved_date TEXT
)

TABLE maintenance_tickets
(
ticket_id TEXT,
equipment_name TEXT,
equipment_id TEXT,
category TEXT,
campus TEXT,
issue_type TEXT,
fault_code TEXT,
raised_by TEXT,
raised_date TEXT,
resolved_date TEXT,
status TEXT,
resolution_note TEXT
)
"""


# =====================================================
# PROMPTS
# =====================================================

SQL_PROMPT = """
You are an expert SQLite developer.

Database Schema:

{schema}

Rules:
1. Return ONLY SQL.
2. SQLite syntax only.
3. Use only existing tables and columns.
4. Generate a single SELECT query.
5. Never generate UPDATE, DELETE, INSERT, DROP, ALTER.
6. Do not use markdown.
7. Do not explain anything.

Question:
{question}
"""


ANSWER_PROMPT = """
You are a healthcare analytics assistant.

Question:
{question}

SQL Query:
{sql}

SQL Result:
{result}

Provide a concise business answer.
"""


# =====================================================
# STEP 1
# NL -> SQL
# =====================================================

def generate_sql(question: str) -> str:

    prompt = SQL_PROMPT.format(
        schema=DATABASE_SCHEMA,
        question=question
    )

    response = llm.invoke(prompt)

    return response.content.strip()


# =====================================================
# STEP 2
# CLEAN SQL
# =====================================================

def clean_sql(raw_sql: str) -> str:

    sql = raw_sql.strip()

    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")

    lines = sql.splitlines()

    for line in lines:

        line = line.strip()

        if (
            line.upper().startswith("SELECT")
            or line.upper().startswith("WITH")
        ):
            return line

    return sql.strip()


# =====================================================
# VALIDATE SQL
# =====================================================

def validate_sql(sql: str):

    sql_upper = sql.upper()

    forbidden = [
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "ALTER",
        "TRUNCATE",
        "CREATE"
    ]

    for keyword in forbidden:

        if keyword in sql_upper:

            raise ValueError(
                f"Forbidden SQL detected: {keyword}"
            )

    if not (
        sql_upper.startswith("SELECT")
        or sql_upper.startswith("WITH")
    ):
        raise ValueError(
            "Only SELECT queries allowed."
        )


# =====================================================
# STEP 3
# EXECUTE SQL
# =====================================================

def execute_sql(sql: str):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(sql)

    rows = cursor.fetchall()

    conn.close()

    return rows


# =====================================================
# STEP 4
# RESULT -> ANSWER
# =====================================================

def generate_answer(
    question: str,
    sql: str,
    result
):

    prompt = ANSWER_PROMPT.format(
        question=question,
        sql=sql,
        result=result
    )

    response = llm.invoke(prompt)

    return response.content


# =====================================================
# MAIN CHAIN
# =====================================================

def sql_rag_chain(
    question: str,
    role: str
):

    if role not in ALLOWED_SQL_ROLES:

        return {
            "error":
            (
                "SQL analytics access is "
                "restricted to billing_executive "
                "and admin roles."
            )
        }

    # Question -> SQL
    raw_sql = generate_sql(
        question
    )

    print("\nGenerated SQL:")
    print(raw_sql)

    # Clean SQL
    sql = clean_sql(
        raw_sql
    )

    print("\nClean SQL:")
    print(sql)

    # Validate SQL
    validate_sql(sql)

    # Execute
    result = execute_sql(sql)

    print("\nSQL Result:")
    print(result)

    # Answer
    answer = generate_answer(
        question,
        sql,
        result
    )

    return {
        "answer": answer,
        "sql": sql,
        "result": result,
        "retrieval_type": "sql_rag"
    }


# =====================================================
# TEST
# =====================================================

if __name__ == "__main__":

    role = "admin"

    questions = [

        "How many claims are pending?",

        "How many claims are approved?",

        "What is the total claimed amount?",

        "Which department has the highest number of claims?",

        "How many escalated maintenance tickets exist?",

        "Which equipment category has the most maintenance tickets?"
    ]

    for question in questions:

        print("\n" + "=" * 80)

        print("QUESTION:")
        print(question)

        response = sql_rag_chain(
            question=question,
            role=role
        )

        print("\nANSWER:")
        print(response["answer"])