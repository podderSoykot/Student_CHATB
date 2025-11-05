import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from db_connect import get_student_profile_by_id, get_missing_fields
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from AI_buddy.ai import start_learning_buddy_conversation, continue_learning_buddy_chat

app = FastAPI()

class MissingInfoRequest(BaseModel):
    student_id: int

@app.post("/missing_info")
def missing_info(req: MissingInfoRequest):
    try:
        student_id = req.student_id
        profile = get_student_profile_by_id(student_id)
        if not profile:
            raise HTTPException(status_code=404, detail=f"No student found with ID {student_id}")
        missing = get_missing_fields(profile)
        first_name = profile.get('first_name') or profile.get('full_name') or 'Student'
        if missing:
            missing_fields_str = ', '.join(missing)
            message = f"Hey {first_name}, you have not filled {missing_fields_str} data, so fill it."
        else:
            message = f"Hey {first_name}, your profile is complete!"
        return {
            "student_id": student_id,
            "profile": profile,
            "missing_fields": missing,
            "message": message
        }
    except HTTPException:
        raise  # Allow FastAPI HTTPException to propagate
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


class AIBuddyGreetRequest(BaseModel):
    student_id: int

@app.post("/ai_buddy_greet")
def ai_buddy_greet(req: AIBuddyGreetRequest):
    try:
        result = start_learning_buddy_conversation(req.student_id)
        if not result or result.get("error"):
            raise HTTPException(status_code=404, detail=result.get("error", "Student not found."))
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


class AIBuddyChatRequest(BaseModel):
    student_id: int
    messages: List[Dict]

@app.post("/ai_buddy_chat")
def ai_buddy_chat(req: AIBuddyChatRequest):
    try:
        result = continue_learning_buddy_chat(req.student_id, req.messages)
        if not result or result.get("error"):
            raise HTTPException(status_code=400, detail=result.get("error", "AI buddy chat failed."))
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


