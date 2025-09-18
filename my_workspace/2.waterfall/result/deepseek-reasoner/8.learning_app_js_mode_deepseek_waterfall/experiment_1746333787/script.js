// script.js
// Firebase Configuration
const firebaseConfig = {
    apiKey: "YOUR_API_KEY",
    authDomain: "YOUR_AUTH_DOMAIN",
    projectId: "YOUR_PROJECT_ID",
    storageBucket: "YOUR_STORAGE_BUCKET",
    messagingSenderId: "YOUR_SENDER_ID",
    appId: "YOUR_APP_ID"
};

firebase.initializeApp(firebaseConfig);

// State Management
let appState = {
    user: null,
    points: 0,
    currentSection: 'dashboard',
    recordings: []
};

// DOM Elements
const authBtn = document.getElementById('authBtn');
const sections = document.querySelectorAll('.content-section');
const navItems = document.querySelectorAll('.nav-item');
const pointsDisplay = document.getElementById('points');

// Authentication
function initAuth() {
    firebase.auth().onAuthStateChanged(user => {
        appState.user = user;
        authBtn.textContent = user ? 'Logout' : 'Login';
        if(user) updatePoints(100);
    });
}

authBtn.addEventListener('click', () => {
    if(appState.user) {
        firebase.auth().signOut();
    } else {
        firebase.auth().signInWithPopup(new firebase.auth.GoogleAuthProvider());
    }
});

// Navigation
navItems.forEach(item => {
    item.addEventListener('click', () => {
        document.querySelector(`#${appState.currentSection}`).classList.remove('active');
        appState.currentSection = item.dataset.section;
        document.querySelector(`#${appState.currentSection}`).classList.add('active');
        navItems.forEach(nav => nav.classList.remove('active'));
        item.classList.add('active');
    });
});

// Flashcards System
function handleSwipe(direction) {
    const flashcard = document.querySelector('.flashcard');
    flashcard.style.transform = `rotateY(${direction === 'left' ? -180 : 180}deg)`;
    setTimeout(() => flashcard.remove(), 500);
}

// Progress Tracking
function initCharts() {
    new Chart(document.getElementById('progressChart'), {
        type: 'radar',
        data: {
            labels: ['Vocabulary', 'Grammar', 'Listening', 'Speaking'],
            datasets: [{
                label: 'Skill Level',
                data: [75, 60, 80, 50],
                backgroundColor: 'rgba(52, 152, 219, 0.2)'
            }]
        }
    });
}

// Speaking Practice
let mediaRecorder;
navigator.mediaDevices.getUserMedia({ audio: true })
    .then(stream => {
        mediaRecorder = new MediaRecorder(stream);
        mediaRecorder.ondataavailable = e => {
            appState.recordings.push(e.data);
        };
    });

document.getElementById('recordBtn').addEventListener('click', () => {
    if(mediaRecorder.state === 'recording') {
        mediaRecorder.stop();
        document.getElementById('recordBtn').classList.remove('recording');
    } else {
        mediaRecorder.start();
        document.getElementById('recordBtn').classList.add('recording');
    }
});

// Gamification
function updatePoints(points) {
    appState.points += points;
    pointsDisplay.textContent = `Points: ${appState.points}`;
}

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    initAuth();
    initCharts();
});