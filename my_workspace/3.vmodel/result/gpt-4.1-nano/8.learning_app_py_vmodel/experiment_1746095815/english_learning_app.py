# english_learning_app.py
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
import datetime
import random
import threading

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# In-memory "database" for demonstration purposes
users = {}
contents = {}
exercises = {}
dialogues = {}
badges = {}
user_progress = {}
user_badges = {}
user_points = {}

# Sample data initialization
def init_sample_data():
    # Sample vocabulary content
    content_id = str(uuid.uuid4())
    contents[content_id] = {
        'contentID': content_id,
        'title': 'Basic Vocabulary',
        'type': 'Vocabulary',
        'difficulty': 'Easy',
        'contentData': [
            {'word': 'Apple', 'definition': 'A fruit'},
            {'word': 'Book', 'definition': 'A set of written pages'},
            {'word': 'Car', 'definition': 'A vehicle'}
        ],
        'tags': ['food', 'objects'],
        'version': 1,
        'status': 'Published'
    }
    # Sample grammar content
    grammar_id = str(uuid.uuid4())
    contents[grammar_id] = {
        'contentID': grammar_id,
        'title': 'Present Simple Tense',
        'type': 'Grammar',
        'difficulty': 'Medium',
        'contentData': {
            'rules': 'Use base form of verb for he/she/it with s/es.',
            'examples': ['I eat', 'He eats']
        },
        'tags': ['verbs', 'tenses'],
        'version': 1,
        'status': 'Published'
    }

init_sample_data()

# Helper functions
def get_user(user_id):
    return users.get(user_id)

def create_user(username, email, password):
    user_id = str(uuid.uuid4())
    password_hash = generate_password_hash(password)
    users[user_id] = {
        'userID': user_id,
        'username': username,
        'email': email,
        'passwordHash': password_hash,
        'profile': {
            'name': username,
            'preferences': {
                'learningGoals': '',
                'preferredContent': '',
                'notificationSettings': True
            }
        },
        'progress': {
            'vocabScores': {},
            'grammarScores': {},
            'pronunciationScores': {},
            'conversationLogs': []
        },
        'badges': [],
        'points': 0
    }
    user_progress[user_id] = users[user_id]['progress']
    user_badges[user_id] = []
    user_points[user_id] = 0
    return user_id

def authenticate_user(email, password):
    for user in users.values():
        if user['email'] == email and check_password_hash(user['passwordHash'], password):
            return user['userID']
    return None

def get_content_by_id(content_id):
    return contents.get(content_id)

def generate_vocab_flashcard(user_id):
    # For simplicity, pick a random word not yet mastered
    vocab_scores = users[user_id]['progress']['vocabScores']
    unmastered = [content for content in contents.values() if content['type']=='Vocabulary']
    word = random.choice(unmastered)
    word_data = random.choice(word['contentData'])
    question = f"What is the meaning of '{word_data['word']}'?"
    answer = word_data['definition']
    return {'question': question, 'answer': answer, 'word': word_data['word']}

def generate_grammar_exercise():
    # For simplicity, generate a fill-in-the-blank question
    exercises_list = [c for c in contents.values() if c['type']=='Grammar']
    if not exercises_list:
        return None
    content = random.choice(exercises_list)
    rule = content['contentData']['rules']
    example = random.choice(content['contentData']['examples'])
    question = f"Fill in the blank: {example.replace(' ', ' ____ ')}"
    correct_answer = example.split()[0]
    return {'question': question, 'answer': correct_answer}

def recognize_speech(audio_data):
    # Placeholder for speech recognition API call
    # In real implementation, send audio_data to external API
    # Here, simulate recognition
    return "simulated transcribed text"

def evaluate_pronunciation(user_audio):
    # Placeholder for pronunciation evaluation
    # In real implementation, process audio and compare phonemes
    # Here, simulate score
    score = random.randint(50, 100)
    return score

def generate_ai_response(prompt, history):
    # Placeholder for GPT API call
    responses = [
        "That's interesting! Tell me more.",
        "Can you explain that further?",
        "Great job! Keep practicing.",
        "Let's try a different topic."
    ]
    return random.choice(responses)

def check_badges(user_id):
    # Simple badge rules
    user = users[user_id]
    points = user['points']
    badges_earned = user['badges']
    # Example badge
    if points >= 100 and not any(b['name']=='Vocabulary Master' for b in badges_earned):
        badge_id = str(uuid.uuid4())
        badge = {
            'badgeID': badge_id,
            'name': 'Vocabulary Master',
            'description': 'Mastered 100 words.',
            'criteria': 'Mastered 100 words.',
            'dateEarned': datetime.datetime.now()
        }
        badges_earned.append(badge)
        user['badges'] = badges_earned
    # Add more badge rules as needed

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        # Check if email exists
        if any(u['email'] == email for u in users.values()):
            return "Email already registered."
        user_id = create_user(username, email, password)
        session['user_id'] = user_id
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user_id = authenticate_user(email, password)
        if user_id:
            session['user_id'] = user_id
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials."
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    user = users[user_id]
    progress = user['progress']
    badges_list = user['badges']
    points = user['points']
    return render_template('dashboard.html', user=user, progress=progress, badges=badges_list, points=points)

@app.route('/content/<content_id>')
def view_content(content_id):
    content = get_content_by_id(content_id)
    if not content:
        return "Content not found."
    return render_template('content.html', content=content)

@app.route('/api/get_vocab_flashcard')
def get_vocab_flashcard():
    if 'user_id' not in session:
        return jsonify({'error':'Not logged in'}), 401
    user_id = session['user_id']
    flashcard = generate_vocab_flashcard(user_id)
    return jsonify(flashcard)

@app.route('/api/get_grammar_exercise')
def get_grammar_exercise():
    exercise = generate_grammar_exercise()
    if not exercise:
        return jsonify({'error':'No grammar exercises available'}), 404
    return jsonify(exercise)

@app.route('/api/submit_exercise', methods=['POST'])
def submit_exercise():
    if 'user_id' not in session:
        return jsonify({'error':'Not logged in'}), 401
    data = request.json
    exercise_type = data.get('type')
    answer = data.get('answer')
    correct = False
    user_id = session['user_id']
    if exercise_type == 'Vocabulary':
        word = data.get('word')
        vocab_scores = users[user_id]['progress']['vocabScores']
        # For simplicity, assume correct if answer matches definition
        vocab_scores[word] = 1 if answer.lower() == 'a fruit' else 0
        users[user_id]['progress']['vocabScores'] = vocab_scores
        if vocab_scores[word] == 1:
            correct = True
            users[user_id]['points'] += 10
    elif exercise_type == 'Grammar':
        correct_answer = data.get('correct_answer')
        user_answer = answer
        grammar_scores = users[user_id]['progress']['grammarScores']
        grammar_scores[exercise_type] = 1 if user_answer == correct_answer else 0
        users[user_id]['progress']['grammarScores'] = grammar_scores
        if user_answer == correct_answer:
            correct = True
            users[user_id]['points'] += 10
    check_badges(user_id)
    return jsonify({'correct': correct})

@app.route('/api/recognize_speech', methods=['POST'])
def recognize_speech_route():
    if 'user_id' not in session:
        return jsonify({'error':'Not logged in'}), 401
    # In real implementation, get audio data from request.files
    # Here, simulate recognition
    transcribed_text = recognize_speech(None)
    return jsonify({'transcribedText': transcribed_text})

@app.route('/api/conversation', methods=['POST'])
def conversation():
    if 'user_id' not in session:
        return jsonify({'error':'Not logged in'}), 401
    data = request.json
    user_prompt = data.get('prompt')
    user_id = session['user_id']
    history = users[user_id]['progress']['conversationLogs']
    response_text = generate_ai_response(user_prompt, history)
    # Save dialogue
    dialogue_id = str(uuid.uuid4())
    dialogue = {
        'dialogueID': dialogue_id,
        'userID': user_id,
        'history': history,
        'context': user_prompt
    }
    dialogues[dialogue_id] = dialogue
    # Append to user's conversation logs
    users[user_id]['progress']['conversationLogs'].append({'user': user_prompt, 'ai': response_text})
    return jsonify({'response': response_text})

@app.route('/api/get_progress')
def get_progress():
    if 'user_id' not in session:
        return jsonify({'error':'Not logged in'}), 401
    user_id = session['user_id']
    progress = users[user_id]['progress']
    return jsonify(progress)

@app.route('/api/get_badges')
def get_badges():
    if 'user_id' not in session:
        return jsonify({'error':'Not logged in'}), 401
    user_id = session['user_id']
    return jsonify(users[user_id]['badges'])

@app.route('/admin')
def admin():
    # Simple admin page
    return render_template('admin.html', contents=contents)

@app.route('/admin/content', methods=['GET', 'POST'])
def manage_content():
    if request.method == 'POST':
        # For simplicity, only add new content
        title = request.form['title']
        ctype = request.form['type']
        difficulty = request.form['difficulty']
        contentData = request.form['contentData']
        content_id = str(uuid.uuid4())
        contents[content_id] = {
            'contentID': content_id,
            'title': title,
            'type': ctype,
            'difficulty': difficulty,
            'contentData': contentData,
            'tags': [],
            'version': 1,
            'status': 'Draft'
        }
        return redirect(url_for('admin'))
    return render_template('manage_content.html')

# Templates
# For simplicity, define templates as strings here
# In real app, use separate HTML files in templates folder

from flask import Markup

@app.context_processor
def inject_templates():
    index_html = '''
    <!doctype html>
    <title>English Learning Companion</title>
    <h1>Welcome to the English Learning Companion</h1>
    <a href="/register">Register</a> | <a href="/login">Login</a>
    '''
    register_html = '''
    <!doctype html>
    <title>Register</title>
    <h1>Register</h1>
    <form method="post">
      Username: <input type="text" name="username" required><br>
      Email: <input type="email" name="email" required><br>
      Password: <input type="password" name="password" required><br>
      <input type="submit" value="Register">
    </form>
    '''
    login_html = '''
    <!doctype html>
    <title>Login</title>
    <h1>Login</h1>
    <form method="post">
      Email: <input type="email" name="email" required><br>
      Password: <input type="password" name="password" required><br>
      <input type="submit" value="Login">
    </form>
    '''
    dashboard_html = '''
    <!doctype html>
    <title>Dashboard</title>
    <h1>Dashboard</h1>
    <p>Welcome, {{ user['username'] }}!</p>
    <p>Points: {{ points }}</p>
    <h2>Progress</h2>
    <h3>Vocabulary Scores</h3>
    <ul>
    {% for word, score in progress['vocabScores'].items() %}
      <li>{{ word }}: {{ 'Mastered' if score==1 else 'Learning' }}</li>
    {% endfor %}
    </ul>
    <h3>Grammar Scores</h3>
    <ul>
    {% for exercise, score in progress['grammarScores'].items() %}
      <li>{{ exercise }}: {{ 'Correct' if score==1 else 'Incorrect' }}</li>
    {% endfor %}
    </ul>
    <h3>Badges</h3>
    <ul>
    {% for badge in badges %}
      <li>{{ badge['name'] }} - {{ badge['description'] }}</li>
    {% endfor %}
    </ul>
    <a href="/logout">Logout</a>
    '''
    content_html = '''
    <!doctype html>
    <title>{{ content['title'] }}</title>
    <h1>{{ content['title'] }}</h1>
    <p>Type: {{ content['type'] }}</p>
    <p>Difficulty: {{ content['difficulty'] }}</p>
    <h2>Content Data</h2>
    <pre>{{ content['contentData'] }}</pre>
    <a href="/dashboard">Back to Dashboard</a>
    '''
    admin_html = '''
    <!doctype html>
    <title>Admin Panel</title>
    <h1>Admin Content Management</h1>
    <a href="/admin/content">Add New Content</a>
    <h2>Existing Contents</h2>
    <ul>
    {% for c in contents.values() %}
      <li>{{ c['title'] }} - {{ c['type'] }} - {{ c['status'] }}</li>
    {% endfor %}
    </ul>
    <a href="/">Back to Home</a>
    '''
    manage_content_html = '''
    <!doctype html>
    <title>Add Content</title>
    <h1>Add New Content</h1>
    <form method="post">
      Title: <input type="text" name="title" required><br>
      Type: <select name="type">
        <option value="Vocabulary">Vocabulary</option>
        <option value="Grammar">Grammar</option>
      </select><br>
      Difficulty: <select name="difficulty">
        <option value="Easy">Easy</option>
        <option value="Medium">Medium</option>
        <option value="Hard">Hard</option>
      </select><br>
      Content Data (JSON): <textarea name="contentData" rows="5" cols="50" required></textarea><br>
      <input type="submit" value="Add Content">
    </form>
    <a href="/admin">Back to Admin</a>
    '''
    return dict(
        index_html=Markup(index_html),
        register_html=Markup(register_html),
        login_html=Markup(login_html),
        dashboard_html=Markup(dashboard_html),
        content_html=Markup(content_html),
        admin_html=Markup(admin_html),
        manage_content_html=Markup(manage_content_html)
    )

@app.route('/templates/<template_name>')
def render_template_route(template_name):
    # For demonstration, route to templates
    templates_map = {
        'index.html': 'index_html',
        'register.html': 'register_html',
        'login.html': 'login_html',
        'dashboard.html': 'dashboard_html',
        'content.html': 'content_html',
        'admin.html': 'admin_html',
        'manage_content.html': 'manage_content_html'
    }
    template_var = templates_map.get(template_name)
    if not template_var:
        return "Template not found."
    return render_template_string(globals()[template_var])

# Overriding render_template to use our inline templates
def render_template(template_name, **context):
    templates_map = {
        'index.html': 'index_html',
        'register.html': 'register_html',
        'login.html': 'login_html',
        'dashboard.html': 'dashboard_html',
        'content.html': 'content_html',
        'admin.html': 'admin_html',
        'manage_content.html': 'manage_content_html'
    }
    template_var = templates_map.get(template_name)
    if not template_var:
        return "Template not found."
    return render_template_string(globals()[template_var], **context)

from flask import render_template_string

if __name__ == '__main__':
    app.run(debug=True)