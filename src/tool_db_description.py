import os
import json
import traceback
from typing import Any, Dict, List
from .firebase_client import db
from .config import MEDIA_COLLECTION_NAME, QUERY_DEFAULT_LIMIT
from google import genai
from google.genai import types

def raw_descriptions(limit: int) -> List[Dict[str, Any]]:
    coll = db.collection(MEDIA_COLLECTION_NAME)
    docs = coll.stream()
    results: List[Dict[str, Any]] = []
    count = 0
    for doc in docs:
        if count >= limit:
            break
        data = doc.to_dict() or {}
        desc = data.get("combined_description", "")
        if isinstance(desc, str) and desc.strip():
            results.append({
                "id": doc.id,
                "combined_description": desc.strip(),
                "caption": data.get("caption", ""),
                "url": data.get("url", ""),
                "filename": data.get("filename", "")
            })
            count += 1
    return results

def validate_survey_json(survey: Any, memory_ids: List[str]) -> None:
    if not isinstance(survey, list):
        raise ValueError(f"Survey must be a list, got {type(survey)}")
    if len(survey) != 5:
        raise ValueError(f"Survey must have exactly 5 questions, but got {len(survey)}")
    for idx, q in enumerate(survey):
        if not isinstance(q, dict):
            raise ValueError(f"Question {idx+1} must be a dict, got {type(q)}")
        required_keys = {
            "question", "type", "options", "correct_answer",
            "related_memory_ids", "difficulty", "category"
        }
        missing = required_keys - set(q.keys())
        if missing:
            raise ValueError(f"Question {idx+1} missing keys: {missing}")
        if q["type"] != "multiple_choice":
            raise ValueError(f"Question {idx+1} type must be 'multiple_choice', got '{q['type']}'")
        if q["difficulty"] != "easy":
            raise ValueError(f"Question {idx+1} difficulty must be 'easy', got '{q['difficulty']}'")
        opts = q["options"]
        if not isinstance(opts, list) or len(opts) != 4:
            raise ValueError(f"Question {idx+1} options must be list of 4 items, got {opts}")
        if q["correct_answer"] not in opts:
            raise ValueError(f"Question {idx+1} correct_answer '{q['correct_answer']}' not in options {opts}")
        ids = q["related_memory_ids"]
        if not isinstance(ids, list) or not ids:
            raise ValueError(f"Question {idx+1} related_memory_ids must be non‑empty list")
        for mem_id in ids:
            if mem_id not in memory_ids:
                raise ValueError(f"Question {idx+1} related_memory_id '{mem_id}' is not in memories list")

def call_llm(prompt: str, api_key: str) -> str:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            {"role": "user", "parts": [{"text": prompt}]}
        ]
    )
    text_parts = response.candidates[0].content.parts
    full_text = "".join(part.text for part in text_parts if part.text is not None)
    return full_text

# This is now the MCP tool handler signature!
def tool_db_description(params: Dict[str, Any]) -> Dict[str, Any]:
    try:
        prompt = params.get("prompt", "")
        control_params = params.get("params", {})
        limit = int(control_params.get("limit", QUERY_DEFAULT_LIMIT))
        min_memories = int(control_params.get("min_memories", 3))

        all_memories = raw_descriptions(limit * 2)
        total_available = len(all_memories)

        if total_available < min_memories:
            missing_count = min_memories - total_available
            return {
                "status": "waiting",
                "message": f"Not enough images with combined descriptions yet. Need {missing_count} more.",
                "images_with_descriptions": total_available,
                "total_images": total_available,
                "required": min_memories
            }
        memories_to_use = all_memories[:limit]
        used_ids = [m["id"] for m in memories_to_use]
        memory_summary = "\n".join(
            f"Memory {i+1} (ID: {m['id']}): {m['combined_description']}"
            for i, m in enumerate(memories_to_use)
        )

        ids_str = json.dumps(used_ids)
        llm_prompt = f"""You are creating a memory recall survey for a patient with memory issues.
The patient has NOT seen their photos recently and will NOT see the photos during the survey.
The survey tests their general knowledge and recall about their life, possessions, relationships, and experiences.

Based on these memories from their collection (these are descriptions of their photos):
{memory_summary}

Generate exactly 5 questions that:
1. Tests general knowledge and recall about their life (NOT specific photo details)
2. Uses ONLY multiple choice (MCQ) question type - NO short answer questions
3. Uses ONLY \"easy\" difficulty for all questions
4. Focuses on distinctive and memorable aspects of their life
5. Can be completed in 5‑10 minutes

CRITICAL RULES:
- Questions should be about GENERAL KNOWLEDGE, not photo‑specific details
- DO NOT ask \"what is in this photo\" or \"what is this dog doing in this photo\"
- DO ask questions like \"what breed is your dog?\", \"what brand is your car?\", \"what is your sister's name?\"
- DO NOT reference photos, images, or photo IDs in the questions themselves
- Questions should test recall of facts about their life, not visual recognition
- Extract general facts from the memory descriptions and ask about those facts

Return ONLY a JSON array with exactly 5 questions using this exact structure:
[
  {{
    "question": "What breed is your dog?",
    "type": "multiple_choice",
    "options": ["Golden Retriever","Labrador","German Shepherd","Beagle"],
    "correct_answer": "Golden Retriever",
    "related_memory_ids": {ids_str},
    "difficulty": "easy",
    "category": "objects"
  }}
]
Important:
- EXACTLY 5 questions
- type = "multiple_choice" only
- difficulty = "easy" only
- Use actual memory IDs from the provided memories in related_memory_ids
- For "category", use: "people","places","objects",or "events"
- correct_answer must match one of the options
- DO NOT reference photos, images, or photo IDs in the question text
- Return ONLY valid JSON, no markdown, no code‑blocks, no explanations"""

        api_key = os.getenv("GEMINI_KEY")
        if not api_key:
            return {"status": "error", "error": "LLM API key not configured"}

        response_text = call_llm(llm_prompt, api_key)
        cleaned = response_text.strip().replace("``````", "").strip()

        try:
            survey_json = json.loads(cleaned)
        except json.JSONDecodeError as e:
            return {
                "status": "error",
                "error": f"Failed to parse survey JSON: {str(e)}",
                "raw_response": cleaned
            }

        try:
            validate_survey_json(survey_json, used_ids)
        except ValueError as e:
            return {
                "status": "error",
                "error": f"Survey validation failed: {str(e)}",
                "raw_response": survey_json
            }

        return {
            "status": "success",
            "survey": survey_json,
            "total_questions": len(survey_json),
            "memories_used": len(memories_to_use),
            "total_memories_available": total_available
        }

    except Exception as exc:
        traceback.print_exc()
        return {"status": "error", "error": f"Unexpected error: {str(exc)}"}
