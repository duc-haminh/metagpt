# english_learning_app.py
from flask import Flask, render_template, request, jsonify, redirect, url_for, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager, create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, get_jwt
)
import bcrypt
import datetime
import secrets
import speech_recognition as sr
import nltk
from nltk.chat.util import Chat, reflections

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///english.db'
app.config['JWT_SECRET_KEY'] = secrets.token_hex(32)
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = datetime.timedelta(minutes=15)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = datetime.timedelta(days=7)
app.config['JWT_TOKEN_LOCATION'] = ['cookies', 'headers']

jwt = JWTManager(app)
db = SQLAlchemy(app)

# NLTK chatbot setup
pairs = [
    ["hi|hello", ["Hello!", "Hi there!"]],
    ["how are you", ["I'm good, thanks!", "Doing well!"]],
    ["bye|goodbye", ["Goodbye!", "See you later!"]]
]
chatbot = Chat(pairs, reflections)

# Database models
class User(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    proficiency = db.Column(db.String(3), default='A1')
    role = db.Column(db.String(20), default='user')
    badges = db.Column(db.JSON, default=[])
    points = db.Column(db.Integer, default=0)
    last_active = db.Column(db.DateTime)

class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'))
    exercise_type = db.Column(db.String(20))
    score = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)

# Initial database setup
with app.app_context():
    db.create_all()

# Authentication routes
@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    
    if user and bcrypt.checkpw(data['password'].encode(), user.password):
        access_token = create_access_token(identity=user.id, additional_claims={
            'role': user.role,
            'proficiency': user.proficiency
        })
        refresh_token = create_refresh_token(identity=user.id)
        
        response = jsonify(access_token=access_token)
        response.set_cookie('refresh_token', refresh_token, httponly=True, secure=True)
        return response
    
    return jsonify(error="Invalid credentials"), 401

# Protected routes
@app.route('/dashboard')
@jwt_required()
def dashboard():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    progress = Progress.query.filter_by(user_id=user_id).all()
    return render_template('dashboard.html', user=user, progress=progress)

@app.route('/exercises/grammar')
@jwt_required()
def grammar_exercise():
    claims = get_jwt()
    difficulty = request.args.get('difficulty', 1.0)
    context = request.args.get('context', 'general')
    
    # Simplified exercise generation
    exercise = {
        'question': 'Choose the correct form:',
        'options': ['I ___ to school', 'go', 'goes', 'going', 'went'],
        'hints': {'grammar_rule': 'Present simple'}
    }
    return jsonify(exercise)

@app.route('/speech', methods=['POST'])
@jwt_required()
def speech_analysis():
    audio_file = request.files['audio']
    recognizer = sr.Recognizer()
    
    with sr.AudioFile(audio_file) as source:
        audio = recognizer.record(source)
    
    try:
        text = recognizer.recognize_google(audio)
        score = min(100, len(text) * 10)  # Simplified scoring
        return jsonify({'text': text, 'score': score})
    except sr.UnknownValueError:
        return jsonify(error="Could not understand audio"), 400

@app.route('/chat', methods=['POST'])
@jwt_required()
def chat():
    message = request.json.get('message', '')
    response = chatbot.respond(message)
    return jsonify({'response': response or "Could you rephrase that?"})

# Admin interface
@app.route('/admin')
@jwt_required()
def admin_panel():
    claims = get_jwt()
    if claims['role'] != 'admin':
        return jsonify(error="Unauthorized"), 403
    
    users = User.query.all()
    return render_template('admin.html', users=users)

# HTML templates
@app.route('/')
def home():
    return render_template('index.html')

# Template rendering
@app.route('/vocabulary')
@jwt_required()
def vocabulary():
    flashcards = [
        {'word': 'abundant', 'definition': 'existing in large quantities'},
        {'word': 'eloquent', 'definition': 'fluent or persuasive in speaking'}
    ]
    return render_template('vocabulary.html', flashcards=flashcards)

if __name__ == '__main__':
    app.run(debug=True)