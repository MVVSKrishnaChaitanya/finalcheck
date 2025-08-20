from flask import Flask, request, render_template_string, Response
import random, hashlib

app = Flask(__name__)

# -------------------------------
# Question templates
# -------------------------------
MCQ_TEMPLATES = [
    "Which of the following best describes {topic}?",
    "{topic} is mainly applied in which field?",
    "Which statement about {topic} is correct?"
]

SHORT_TEMPLATES = [
    "Explain {topic} with an example.",
    "What are the key features of {topic}?",
    "Differentiate {topic} from related concepts."
]

LONG_TEMPLATES = [
    "Discuss {topic} in detail with real-world applications.",
    "Explain the working of {topic} using a neat diagram.",
    "Write an essay on {topic} and its importance."
]

# -------------------------------
# UI Form
# -------------------------------
HTML_FORM = """
<!DOCTYPE html>
<html>
<head>
  <title>Dynamic Question Paper Generator</title>
</head>
<body style="font-family: Arial; padding:20px; max-width:800px;">
  <h2>📄 Dynamic Question Paper Generator</h2>
  <form action="/generate" method="post">
    <label><b>Syllabus Topics (comma separated):</b></label><br>
    <textarea name="topics" rows="4" cols="70">Logistic Regression, Perceptron, Neural Networks</textarea><br><br>

    <label><b>No. of MCQs:</b></label>
    <input type="number" name="mcq" value="3"><br><br>

    <label><b>No. of Short Questions:</b></label>
    <input type="number" name="short" value="2"><br><br>

    <label><b>No. of Long Questions:</b></label>
    <input type="number" name="long" value="2"><br><br>

    <input type="submit" value="Generate Paper">
  </form>
</body>
</html>
"""

# -------------------------------
# Routes
# -------------------------------
@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_FORM)


@app.route("/generate", methods=["POST"])
def generate():
    topics = [t.strip() for t in request.form.get("topics", "").split(",") if t.strip()]
    mcq_count = int(request.form.get("mcq", 0))
    short_count = int(request.form.get("short", 0))
    long_count = int(request.form.get("long", 0))

    # Seed random → ensures repeatability
    seed_val = hashlib.md5((",".join(topics) + str(mcq_count) + str(short_count) + str(long_count)).encode()).hexdigest()
    random.seed(seed_val)

    paper = []

    for _ in range(mcq_count):
        topic = random.choice(topics)
        q = random.choice(MCQ_TEMPLATES).format(topic=topic)
        paper.append(f"(MCQ) {q}")

    for _ in range(short_count):
        topic = random.choice(topics)
        q = random.choice(SHORT_TEMPLATES).format(topic=topic)
        paper.append(f"(Short) {q}")

    for _ in range(long_count):
        topic = random.choice(topics)
        q = random.choice(LONG_TEMPLATES).format(topic=topic)
        paper.append(f"(Long) {q}")

    # Build HTML
    result_html = "<h2>Generated Question Paper</h2><ol>"
    for q in paper:
        result_html += f"<li>{q}</li>"
    result_html += "</ol>"
    result_html += "<form action='/download' method='post'>"
    result_html += f"<input type='hidden' name='questions' value='{'||'.join(paper)}'>"
    result_html += "<button type='submit'>⬇ Download as Text</button></form>"
    result_html += "<br><a href='/'>🔙 Back</a>"

    return result_html


@app.route("/download", methods=["POST"])
def download():
    questions = request.form.get("questions", "").split("||")
    text_content = "Generated Question Paper\n\n"
    for i, q in enumerate(questions, 1):
        text_content += f"{i}. {q}\n"
    return Response(
        text_content,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment;filename=question_paper.txt"}
    )

# -------------------------------
# Vercel entrypoint
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
