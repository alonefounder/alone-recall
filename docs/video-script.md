# Demo video script — Alone Recall (Fireworks Ultra-fast Buildathon)

Rules from the organizers: the video must include a HUMAN speaker explaining the project
(any native language is fine). AI-generated voiceover makes the submission ineligible.
Length: about 3 minutes. Screen recording + your voice. Four beats:

## 1. The problem (about 30s)
Suggested words:
"Preparing for India's civil services exam, the amount you read is huge, but most of it
evaporates within a week. Rereading feels productive, but recall is what the exam actually
tests. I'm building Alone Recall: an agentic study assistant that forces the one thing
aspirants skip: free recall."

## 2. The walkthrough (about 45s)
Show the README / repo briefly, then say what you built:
- Paste any study material; the agent reads it and writes six free-recall prompts with the
  exact points a good answer must hit.
- You answer from memory; the agent grades point by point, and when you miss something it
  gives a HINT first, never the answer.
- Then an adaptive MCQ drill, one question at a time: Nexus Auto picks the next question to
  re-test the concept you just got wrong before moving on.
- The session ends with a day 1, 3, 7 retest plan focused on what you missed.

## 3. The working demo (about 75s)
On screen, with a real input:
1. Open the app, click "Try a sample (Photosynthesis)", then "Start recall session".
2. Read the first recall prompt aloud, type a short answer from memory (let a couple of
   points be missing on purpose), click "Check my answer".
3. Show the graded output: green hit points, red missed points, and the hint line.
4. Start the MCQ drill, answer one question, show the explanation.
5. Click "Finish & plan retests" and show the day 1/3/7 plan.

## 4. Favorite Nexus feature (about 20s)
Finish with this line, in your own words:
"My favourite feature about Fireworks Nexus is Auto: it routes every step of the study loop
to the right model, so planning and grading run on fast open-weight models and the session
still feels like a frontier tutor, at a fraction of the cost."
Then one concrete example from the build, e.g.: "In my build, the grading step gets routed
differently from planning, and the badge in the top corner shows which model handled each turn."

## Recording tips
- 1280x720 or 1920x1080 screen recording; speak naturally, English or any Indian language.
- Do the demo on the sample material so the flow is smooth; have a wrong-answer moment ready.
- One take is enough; the dashboard also wants a short "builder intro" clip (up to three takes).
