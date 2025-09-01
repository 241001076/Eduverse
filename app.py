from flask import Flask, render_template, request, redirect, url_for, jsonify
import json
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Load lessons & quizzes
with open('data/lessons.json') as f:
    lessons_data = json.load(f)

# Initialize dummy progress (in-memory, for demo)
progress = {
    "points": 0,
    "badges": [],
    "completed_lessons": []
}

@app.route('/')
def index():
    return render_template('index.html', lessons=lessons_data, progress=progress)

@app.route('/lesson/<int:lesson_id>')
def lesson(lesson_id):
    lesson = lessons_data[lesson_id]
    return render_template('lesson.html', lesson=lesson, lesson_id=lesson_id)

@app.route('/quiz/<int:lesson_id>', methods=['GET', 'POST'])
def quiz(lesson_id):
    lesson = lessons_data[lesson_id]
    if request.method == 'POST':
        answers = request.form
        score = 0
        for i, q in enumerate(lesson['quiz']):
            if answers.get(f'q{i}') == q['answer']:
                score += 1
        
        # Update progress
        progress['points'] += score * 10
        if lesson_id not in progress['completed_lessons']:
            progress['completed_lessons'].append(lesson_id)
            progress['badges'].append(f"Badge for {lesson['title']}")

        return redirect(url_for('action', lesson_id=lesson_id))
    return render_template('quiz.html', lesson=lesson, lesson_id=lesson_id)

@app.route('/action/<int:lesson_id>', methods=['GET', 'POST'])
def action(lesson_id):
    lesson = lessons_data[lesson_id]
    if request.method == 'POST':
        file = request.files['proof']
        if file:
            filename = f"{lesson_id}_{file.filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
        return redirect(url_for('vr', lesson_id=lesson_id))
    return render_template('action.html', lesson=lesson)

@app.route('/vr/<int:lesson_id>')
def vr(lesson_id):
    lesson = lessons_data[lesson_id]
    return render_template('vr.html', lesson=lesson)

if __name__ == '__main__':
    app.run(debug=True)
