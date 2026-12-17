# Alone Recall

An agentic study assistant for Indian competitive-exam aspirants (UPSC CSE / IFoS / state PSCs), built for the **Fireworks Ultra-fast Buildathon** (Dec 14-20, 2026) on **Fireworks Nexus**.

## What it does

Paste study material and the agent runs the loop that actually builds retention:

1. **Free recall first** - the agent reads your material and writes 6 recall prompts with the exact points a good answer must hit.
2. **Graded recall with hints before answers** - you write from memory, the agent scores it point-by-point, and when you miss something it gives a nudge first, never the full answer.
3. **Adaptive MCQ drill, one at a time** - Nexus Auto picks the next question, checking the concept you just got wrong before moving on.
4. **Day 1 · 3 · 7 retest plan** - every session ends with a spaced-repetition schedule focused on what you missed.

Built by a founder who used this exact loop to prepare for India's civil services exam.

## Built with Fireworks Nexus

- All agent steps (plan generation, point-level grading, hint writing, adaptive question selection, retest scheduling) run through the **Nexus** OpenAI-compatible endpoint with **Nexus Auto** model routing.
- Nexus Auto sends planning and grading turns to fast open-weight models and keeps heavier reasoning for the tricky grading calls, which is why a full session costs a fraction of one frontier-model session.
- Provider chain in `app/llm.py`: Nexus first, any OpenAI-compatible fallback second, so the demo never hard-fails.

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env   # add NEXUS_API_KEY
uvicorn app.main:app --reload
# open http://127.0.0.1:8000
```

## Screenshots

![Home](docs/screenshot-home.png)
![Session](docs/screenshot-recall.png)

## Demo video script (docs/video-script.md)

The submission requires a human-spoken walkthrough; the four beats and timings are in `docs/video-script.md`.

## Structure

```
app/          FastAPI backend: agent flows, provider chain, SQLite persistence
static/       single-page frontend (no build step)
seed/         sample study material (IFoS Botany: photosynthesis)
```
