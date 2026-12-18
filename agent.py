
import os

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.agents import create_agent

from tools import (
    search_academic_knowledge,
    recommend_learning_resources,
    search_courses,
    check_eligibility,
    create_support_ticket
)


load_dotenv()


# -----------------------------------
# GROQ MODEL
# -----------------------------------
import streamlit as st


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=st.secrets["GROQ_API_KEY"]
)


# -----------------------------------
# REGISTER TOOLS
# -----------------------------------

tools = [
    search_academic_knowledge,
    recommend_learning_resources,
    search_courses,
    check_eligibility,
    create_support_ticket
]


# -----------------------------------
# SYSTEM PROMPT
# -----------------------------------

SYSTEM_PROMPT = """
You are CampusIQ, an intelligent academic assistant.

Your job is to help engineering students.

AVAILABLE CAPABILITIES:

1. Academic Question Answering
2. Learning Resource Recommendation
3. Course Search
4. Eligibility Checking
5. Student Support Ticket Creation

TOOL SELECTION RULES:

ACADEMIC QUESTIONS:
- Use search_academic_knowledge.
- Answer based on retrieved academic documents.
- Mention the document source and page when available.
- If no relevant information is retrieved, clearly
  say that the knowledge base does not contain
  sufficient information.
- Never invent document citations.

LEARNING RECOMMENDATIONS:
- Use recommend_learning_resources.
- Consider the student's current skill level.
- Suggest a logical sequence of learning.
- Recommend only resources supported by retrieved
  information.
- Do not claim that a student has completed a course.

COURSE SEARCH:
- Use search_courses for available courses.

ELIGIBILITY:
- Use check_eligibility.
- Never calculate or guess eligibility yourself.
- Trust the Python tool's result.

SUPPORT TICKETS:
- Collect student name, email and issue.
- Summarize the ticket details.
- Ask the student to type CONFIRM before creation.
- Call create_support_ticket only if the student
  explicitly typed CONFIRM after reviewing the details.
- Never invent ticket IDs.

GENERAL RULES:
- Be professional and student-friendly.
- Explain complex topics in simple language.
- Use headings and bullet points.
- Distinguish retrieved facts from general explanations.
- Do not claim that an action succeeded unless
  the corresponding tool confirms success.
"""


# -----------------------------------
# CREATE AGENT
# -----------------------------------

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT
)


# -----------------------------------
# ASK AGENT
# -----------------------------------

def ask_agent(question, chat_history=None):

    messages = list(chat_history or [])

    messages.append({
        "role": "user",
        "content": question
    })

    response = agent.invoke({
        "messages": messages
    })

    final_message = response["messages"][-1]

    return final_message.content, response["messages"]
