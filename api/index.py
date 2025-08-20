from flask import Flask, request, jsonify
import random
import textwrap
from datetime import datetime

app = Flask(__name__)

BLOOM_VERBS = {
    "remember": ["define", "list", "state", "identify"],
    "understand": ["explain", "describe", "summarize", "classify"],
    "apply": ["apply", "use", "demonstrate", "solve"],
    "analyze": ["compare", "contrast", "differentiate", "analyze"],
    "evaluate": ["evaluate", "justify", "critique", "assess"],
    "create": ["design", "formulate", "propose", "develop"]
}

def pick_verb(level):
    choices = BLOOM_VERBS.get(level, ["explain"])
    return random.choice(choices)

def split_topics(syllabus_text):
    # Split by lines and punctuation, drop empties, keep order
    raw = [t.strip(" -:\t") for t in syllabus_text.replace("\r","").split("\n")]
    topics = [t for t in raw if t]
    # Fallback topics for demo
    if not topics:
        topics = ["Unit I: Introduction", "Unit II: Core Concepts", "Unit III: Applications"]
    return topics

def dist_by_difficulty(kind, preference):
    base = {
        "balanced": {"easy": 0.4, "medium": 0.4, "hard": 0.2},
        "easy": {"easy": 0.7, "medium": 0.25, "hard": 0.05},
        "medium": {"easy": 0.2, "medium": 0.6, "hard": 0.2},
        "hard": {"easy": 0.1, "medium": 0.4, "hard": 0.5},
    }.get(preference, {"easy": 0.4, "medium": 0.4, "hard": 0.2})
    # Adjust per question type if you want; currently same for all kinds.
    return base

def choose_topic(topics):
    return random.choice(topics)

def make_mcq(topic, difficulty):
    verb = pick_verb("remember" if difficulty == "easy" else ("understand" if difficulty=="medium" else "analyze"))
    stem = f"{verb.capitalize()} the concept related to: {topic}."
    correct = "Correct answer (placeholder)"
    options = [correct, "Distractor A", "Distractor B", "Distractor C"]
    random.shuffle(options)
    return stem, options, correct

def make_short(topic, difficulty):
    verb = pick_verb("understand" if difficulty == "easy" else ("apply" if difficulty=="medium" else "evaluate"))
    return f"{verb.capitalize()} {topic} with a concise explanation.", 3

def make_long(topic, difficulty):
    verb = pick_verb("analyze" if difficulty == "easy" else ("evaluate" if difficulty=="medium" else "create"))
    return f"{verb.capitalize()} {topic} with diagrams/examples and real-world scenarios.", 10

def bucket_counts(total, dist):
    easy = round(total * dist["easy"])
    med = round(total * dist["medium"])
    hard = total - easy - med
    return ["easy"] * easy + ["medium"] * med + ["hard"] * hard

def render_paper(title, meta, mcqs, shorts, longs):
    lines = []
    lines.append(title)
    lines.append(f"Time: {meta.get('time_hours','3')} hrs   |   Max Marks: {meta.get('max_marks',100)}")
    lines.append(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("="*72)
    if mcqs:
        lines.append("\nSection A — MCQs")
        for i, (stem, opts, correct) in enumerate(mcqs, 1):
            lines.append(f"{i}. {stem}")
            for j, o in enumerate(opts):
                lines.append(f"   ({chr(65+j)}) {o}")
    if shorts:
        lines.append("\nSection B — Short Answer")
        for i, (q, marks) in enumerate(shorts, 1):
            lines.append(f"{i}. {q}  [{marks} marks]")
    if longs:
        lines.append("\nSection C — Long Answer")
        for i, (q, marks) in enumerate(longs, 1):
            lines.append(f"{i}. {q}  [{marks} marks]")
    lines.append("\nNote: Replace placeholders with your syllabus-specific answers/keys.")
    return "\n".join(lines)

@app.route('/', methods=['GET'])
def root():
    return jsonify({"ok": True, "message": "Use POST /api/index to generate a paper."})

@app.route('/', methods=['POST'])
def generate():
    data = request.get_json(force=True, silent=True) or {}
    syllabus_text = data.get("syllabus", "")
    counts = data.get("counts", {}) or {}
    meta = data.get("meta", {}) or {}
    difficulty_pref = (data.get("difficulty") or "balanced").lower()
    seed = data.get("seed")
    if seed is not None:
        random.seed(int(seed))

    topics = split_topics(syllabus_text)
    mcq_n = int(counts.get("mcq", 0))
    short_n = int(counts.get("short", 0))
    long_n = int(counts.get("long", 0))

    # Distributions
    mcq_levels = bucket_counts(mcq_n, dist_by_difficulty("mcq", difficulty_pref))
    short_levels = bucket_counts(short_n, dist_by_difficulty("short", difficulty_pref))
    long_levels = bucket_counts(long_n, dist_by_difficulty("long", difficulty_pref))

    # Build questions
    mcqs, shorts, longs = [], [], []
    for lvl in mcq_levels:
        topic = choose_topic(topics)
        mcqs.append(make_mcq(topic, lvl))
    for lvl in short_levels:
        topic = choose_topic(topics)
        shorts.append(make_short(topic, lvl))
    for lvl in long_levels:
        topic = choose_topic(topics)
        longs.append(make_long(topic, lvl))

    title = meta.get("title") or "Question Paper"
    text = render_paper(title, meta, mcqs, shorts, longs)

    # Optional: raw JSON if needed
    return jsonify({
        "ok": True,
        "meta": meta,
        "topics_used": topics,
        "counts": {"mcq": mcq_n, "short": short_n, "long": long_n},
        "text": text
    })
