import os
from db_connect import get_student_profile_by_id
import openai

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Start the AI Buddy conversation for a given student

def start_learning_buddy_conversation(student_id):
    student = get_student_profile_by_id(student_id)
    if not student:
        return {"error": f"Student with ID {student_id} not found."}
    first_name = student.get('first_name') or student.get('full_name') or 'Student'

    greeting = f"Hey {first_name}, I am your personalized learning buddy! I'm here to help you achieve real mastery, even after you've completed your course."
    # Reflective follow-up question
    initial_question = (
        "Let's make sure you really feel confident with everything you've learned. "
        "To start, can you tell me which topic from the course you found most challenging or would like to review again?"
    )
    full_prompt = greeting + "\n" + initial_question

    # Use the LLM to simulate continuing the conversation
    system_prompt = (
        f"You are an encouraging learning buddy. The student, {first_name}, just completed the course. "
        "Respond in a friendly, supportive way—acknowledge their effort, then ask what they'd most like to review or master next."
    )
    openai_messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": full_prompt}
    ]
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=openai_messages,
            max_tokens=300
        )
        ai_buddy_message = response.choices[0].message.content
        return {
            "student": student,
            "greeting": greeting,
            "question": initial_question,
            "ai_buddy_message": ai_buddy_message
        }
    except Exception as e:
        return {
            "student": student,
            "greeting": greeting,
            "question": initial_question,
            "error": f"LLM call failed: {e}"
        }


def continue_learning_buddy_chat(student_id, messages):
    student = get_student_profile_by_id(student_id)
    if not student:
        return {"error": f"Student with ID {student_id} not found."}
    first_name = student.get('first_name') or student.get('full_name') or 'Student'
    # Insert a friendly system prompt at the front if not present
    system_prompt = (
        f"You are a helpful and supportive AI mentor named AI Buddy, talking to student {first_name}. "
        "Your tone is encouraging and personal. Give clear explanations, target their course subject, and provide actionable feedback. "
        "Check for misunderstandings, encourage reflection, and always motivate them!"
    )
    if not messages or messages[0].get('role') != 'system':
        messages = [{"role": "system", "content": system_prompt}] + messages
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            max_tokens=400
        )
        ai_reply = response.choices[0].message.content
        return {"ai_message": ai_reply}
    except Exception as e:
        return {"error": f"LLM call failed: {e}"}
