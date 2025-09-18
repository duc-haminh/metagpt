// script.js
let user = {
    username: '',
    points: 0,
    badges: [],
    progress: {}
};

const flashcards = [];
const lessons = [
    { title: "Present Simple", content: "The present simple tense is used to describe habits and routines." },
    { title: "Past Simple", content: "The past simple tense is used to describe actions that happened in the past." }
];

let mediaRecorder;
let audioChunks = [];

function showSection(section) {
    const sections = document.querySelectorAll('.section');
    sections.forEach(s => s.classList.add('hidden'));
    document.getElementById(section).classList.remove('hidden');
}

function login() {
    user.username = document.getElementById('username').value;
    user.password = document.getElementById('password').value; // In a real app, validate this with a backend
    user.points = 0; // Reset points on login
    user.badges = [];
    user.progress = {};
    document.getElementById('points').innerText = user.points;
    showSection('vocabulary');
}

function addFlashcard() {
    const flashcardText = document.getElementById('new-flashcard').value;
    if (flashcardText) {
        flashcards.push(flashcardText);
        document.getElementById('new-flashcard').value = '';
        displayFlashcards();
    }
}

function displayFlashcards() {
    const container = document.getElementById('flashcard-container');
    container.innerHTML = '';
    flashcards.forEach((card, index) => {
        const flashcard = document.createElement('div');
        flashcard.innerText = card;
        const removeButton = document.createElement('button');
        removeButton.innerText = 'Remove';
        removeButton.onclick = () => removeFlashcard(index);
        flashcard.appendChild(removeButton);
        container.appendChild(flashcard);
    });
}

function removeFlashcard(index) {
    flashcards.splice(index, 1);
    displayFlashcards();
}

function loadLessons() {
    const lessonList = document.getElementById('lesson-list');
    lessons.forEach(lesson => {
        const lessonItem = document.createElement('div');
        lessonItem.innerText = lesson.title;
        lessonItem.onclick = () => displayLesson(lesson);
        lessonList.appendChild(lessonItem);
    });
}

function displayLesson(lesson) {
    const lessonContent = document.getElementById('lesson-list');
    lessonContent.innerHTML = `<h3>${lesson.title}</h3><p>${lesson.content}</p>`;
}

function startRecording() {
    navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.start();
            mediaRecorder.ondataavailable = event => {
                audioChunks.push(event.data);
            };
            mediaRecorder.onstop = () => {
                const audioBlob = new Blob(audioChunks);
                const audioUrl = URL.createObjectURL(audioBlob);
                document.getElementById('recorded-audio').src = audioUrl;
                audioChunks = [];
                evaluatePronunciation(audioBlob);
            };
        });
}

function stopRecording() {
    mediaRecorder.stop();
}

function evaluatePronunciation(audioBlob) {
    // Placeholder for evaluation logic
    document.getElementById('evaluation').innerText = "Pronunciation evaluated!";
}

function updateProgress() {
    // Placeholder for progress tracking logic
    user.points += 10; // Example increment
    document.getElementById('points').innerText = user.points;
}

function init() {
    loadLessons();
    showSection('home');
}

window.onload = init;