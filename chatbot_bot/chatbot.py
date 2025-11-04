import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from db_connect import get_student_profile_by_id, get_missing_fields
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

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


