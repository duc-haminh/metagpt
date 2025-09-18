// script.js
const vocabularyWords = [
    { word: "apple", definition: "A fruit that is typically red, green, or yellow." },
    { word: "book", definition: "A set of written or printed pages, usually bound with a protective cover." },
    { word: "car", definition: "A road vehicle, typically with four wheels, powered by an internal combustion engine." }
];

let currentWordIndex = 0;

function loadWord() {
    const wordDefinition = document.getElementById('word-definition');
    wordDefinition.textContent = vocabularyWords[currentWordIndex].definition;
}

function submitAnswer() {
    const userAnswer = document.getElementById('user-answer').value;
    const feedback = document.getElementById('feedback');
    
    if (userAnswer.toLowerCase() === vocabularyWords[currentWordIndex].word) {
        feedback.textContent = "Correct! The word is " + vocabularyWords[currentWordIndex].word + ".";
    } else {
        feedback.textContent = "Incorrect. Try again!";
    }
}

document.getElementById('submit-answer').addEventListener('click', submitAnswer);
document.addEventListener('DOMContentLoaded', loadWord);