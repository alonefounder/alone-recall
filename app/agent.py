"""Alone Recall agent flows: material -> free-recall prompts -> graded answers -> MCQs one at a time -> day 1/3/7 retests."""
from .llm import ask_json

SYS = """You are Alone, a study assistant for Indian competitive exam aspirants (UPSC CSE / IFoS and state PSCs).
You write in clear, exam-focused English. You never invent facts; you ground everything in the study material given to you.
Return ONLY valid JSON, no markdown fences, no commentary."""

def make_plan(material: str):
    data, meta = ask_json(SYS, f"""Read this study material and produce a JSON plan for a free-recall study session.
Material:
\"\"\"{material[:12000]}\"\"\"
Return JSON: {{"topic": str, "summary": str (<=60 words), "recall_prompts": [{{"id": "r1", "prompt": str, "expected_points": [str, ...] (3-6 short bullet points a good answer must hit), "difficulty": "easy|medium|hard"}}] (exactly 6 prompts, spread across the material, ordered easy->hard), "mcqs": [{{"id": "m1", "question": str, "options": [str,str,str,str], "answer_index": 0-3, "explanation": str}}] (exactly 8 MCQs), "key_terms": [str] (6-10 terms)}}""")
    return data, meta

def grade_recall(prompt_text: str, expected: list, answer: str):
    data, meta = ask_json(SYS, f"""A student answered a free-recall prompt. Grade it strictly but kindly, like a tutor.
Prompt: {prompt_text}
Points a good answer must hit: {json.dumps(expected)}
Student answer: \"\"\"{answer[:4000]}\"\"\"
Return JSON: {{"verdict": "solid|partial|missed", "score": 0-100, "hit_points": [str], "missed_points": [str], "hint": str (if score<80: ONE nudge toward the missing points, do NOT give the answer), "model_answer": str (<=80 words, the model answer to compare against)}}""")
    return data, meta

def hint_first(prompt_text: str, expected: list, answer: str):
    data, meta = ask_json(SYS, f"""The student's recall answer was weak. Give ONLY a hint, never the answer.
Prompt: {prompt_text}
Expected points: {json.dumps(expected)}
Student answer: \"\"\"{answer[:2000]}\"\"\"
Return JSON: {{"hint": str (one or two sentences pointing at the missing area), "missing_areas": [str]}}""")
    return data, meta

def next_mcq(mcqs: list, asked: list, last_wrong_topics: list):
    data, meta = ask_json(SYS, f"""Pick the next MCQ for an adaptive session, one at a time.
Bank: {json.dumps(mcqs)[:6000]}
Already asked ids: {json.dumps(asked)}
Topics the student got wrong so far: {json.dumps(last_wrong_topics)}
Rule: if there were recent wrongs, the next question should test a related concept at the same difficulty (mastery check), otherwise move forward.
Return JSON: {{"pick_id": str, "why": str (<=25 words)}}""")
    return data, meta

def schedule_review(topic: str, weak_points: list):
    data, meta = ask_json(SYS, f"""Topic: {topic}. Weak points from the session: {json.dumps(weak_points)}
Return JSON: {{"reviews": [{{"day_offset": 1, "kind": "recall", "focus": str}}, {{"day_offset": 3, "kind": "mcq", "focus": str}}, {{"day_offset": 7, "kind": "recall", "focus": str}}]}}""")
    return data, meta
