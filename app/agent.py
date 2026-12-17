"""Alone Recall agent flows: material -> free-recall prompts -> graded answers -> MCQs one at a time -> day 1/3/7 retests."""
import json
from .llm import ask_json

SYS = """You are Alone, a study assistant for Indian competitive exam aspirants (UPSC CSE / IFoS and state PSCs).
You write in clear, exam-focused English. You never invent facts; you ground everything in the study material given to you.
Return ONLY valid JSON, no markdown fences, no commentary."""

def make_recall_plan(material: str):
    data, meta = ask_json(SYS, 'Read this study material and produce the recall half of a free-recall study session.\nMaterial:\n"""\n' + material[:12000] + '\n"""\nReturn JSON: {"topic": str, "summary": str (<=60 words), "recall_prompts": [{"id": "r1", "prompt": str, "expected_points": [str, ...] (3-6 short bullet points a good answer must hit), "difficulty": "easy|medium|hard"}] (exactly 6 prompts, spread across the material, ordered easy->hard), "key_terms": [str] (6-10 terms)}')
    return data, meta

def make_mcq_bank(material: str):
    data, meta = ask_json(SYS, 'Read this study material and write an exam-style MCQ bank.\nMaterial:\n"""\n' + material[:12000] + '\n"""\nReturn JSON: {"mcqs": [{"id": "m1", "question": str, "options": [str,str,str,str], "answer_index": 0-3, "explanation": str}] (exactly 8 MCQs, UPSC/IFoS prelims style, four options each, exact answer index, one-line explanation)}')
    return data, meta

def grade_recall(prompt_text: str, expected: list, answer: str):
    data, meta = ask_json(SYS, 'A student answered a free-recall prompt. Grade it strictly but kindly, like a tutor.\nPrompt: ' + prompt_text + '\nPoints a good answer must hit: ' + json.dumps(expected) + '\nStudent answer: """' + answer[:4000] + '"""\nReturn JSON: {"verdict": "solid|partial|missed", "score": 0-100, "hit_points": [str], "missed_points": [str], "hint": str (if score<80: ONE nudge toward the missing points, do NOT give the answer), "model_answer": str (<=80 words, the model answer to compare against)}')
    return data, meta

def hint_first(prompt_text: str, expected: list, answer: str):
    data, meta = ask_json(SYS, 'The student\'s recall answer was weak. Give ONLY a hint, never the answer.\nPrompt: ' + prompt_text + '\nExpected points: ' + json.dumps(expected) + '\nStudent answer: """' + answer[:2000] + '"""\nReturn JSON: {"hint": str (one or two sentences pointing at the missing area), "missing_areas": [str]}')
    return data, meta

def next_mcq(mcqs: list, asked: list, last_wrong_topics: list):
    data, meta = ask_json(SYS, 'Pick the next MCQ for an adaptive session, one at a time.\nBank: ' + json.dumps(mcqs)[:6000] + '\nAlready asked ids: ' + json.dumps(asked) + '\nTopics the student got wrong so far: ' + json.dumps(last_wrong_topics) + '\nRule: if there were recent wrongs, the next question should test a related concept at the same difficulty (mastery check), otherwise move forward.\nReturn JSON: {"pick_id": str, "why": str (<=25 words)}')
    return data, meta

def schedule_review(topic: str, weak_points: list):
    data, meta = ask_json(SYS, 'Topic: ' + topic + '. Weak points from the session: ' + json.dumps(weak_points) + '\nReturn JSON: {"reviews": [{"day_offset": 1, "kind": "recall", "focus": str}, {"day_offset": 3, "kind": "mcq", "focus": str}, {"day_offset": 7, "kind": "recall", "focus": str}]}')
    return data, meta
