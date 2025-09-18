// script.js

// Core classes based on the class diagram
class App {
    constructor() {
        this.uiManager = new UIManager();
        this.contentManager = new ContentManager();
        this.progressTracker = new ProgressTracker();
        this.state = {
            currentModule: null,
            currentContent: null,
            userProgress: {}
        };
        this.initialize();
    }

    initialize() {
        // Load user data if any
        this.loadUserData();

        // Setup navigation buttons
 document.getElementById('nav-vocab').addEventListener('click', () => this.loadVocabularyModule());
        document.getElementById('nav-grammar').addEventListener('click', () => this.loadGrammarModule());
        document.getElementById('nav-pronunciation').addEventListener('click', () => this.loadPronunciationModule());
        document.getElementById('nav-progress').addEventListener('click', () => this.showProgress());

        // Load default module
        this.loadVocabularyModule();
    }

    loadVocabularyModule() {
        this.state.currentModule = 'Vocabulary';
        this.uiManager.renderVocabularySection();
        this.contentManager.fetchVocabulary().then(vocab => {
            this.state.currentContent = vocab;
            this.uiManager.displayVocabulary(vocab);
        });
    }

    loadGrammarModule() {
        this.state.currentModule = 'Grammar';
        this.uiManager.renderGrammarSection();
        // For now, placeholder
        this.uiManager.displayGrammarPlaceholder();
    }

    loadPronunciationModule() {
        this.state.currentModule = 'Pronunciation';
        this.uiManager.renderPronunciationSection();
        // For now, placeholder
        this.uiManager.displayPronunciationPlaceholder();
    }

    showProgress() {
        this.uiManager.renderProgressSection();
        this.progressTracker.getProgress().then(progress => {
            this.uiManager.displayProgress(progress);
        });
    }

    loadUserData() {
        const data = localStorage.getItem('userData');
        if (data) {
            this.state.userProgress = JSON.parse(data);
        }
    }

    saveUserData() {
        localStorage.setItem('userData', JSON.stringify(this.state.userProgress));
    }
}

class UIManager {
    constructor() {
        this.contentArea = document.getElementById('content-area');
        this.sections = {
            vocabulary: document.createElement('section'),
            grammar: document.createElement('section'),
            pronunciation: document.createElement('section'),
            progress: document.createElement('section')
        };
        // Append sections to content area
        for (let key in this.sections) {
            this.contentArea.appendChild(this.sections[key]);
        }
    }

    clearSections() {
        for (let key in this.sections) {
            this.sections[key].classList.remove('active');
            this.sections[key].innerHTML = '';
        }
    }

    renderVocabularySection() {
        this.clearSections();
        const section = this.sections.vocabulary;
        section.classList.add('active');
        section.innerHTML = `
            <h2>Vocabulary Practice</h2>
            <div id="vocab-quiz" class="quiz"></div>
            <div class="feedback" id="vocab-feedback"></div>
        `;
        // Initialize vocabulary quiz
        if (app.state.currentContent) {
            this.displayVocabulary(app.state.currentContent);
        }
    }

    displayVocabulary(vocabList) {
        const quizDiv = document.getElementById('vocab-quiz');
        const feedbackDiv = document.getElementById('vocab-feedback');
        quizDiv.innerHTML = '';

        // For simplicity, present one question at a time
        if (vocabList.length === 0) {
            quizDiv.innerHTML = '<p>No vocabulary data available.</p>';
            return;
        }

        // Pick a random word
        const wordObj = vocabList[Math.floor(Math.random() * vocabList.length)];
        const { word, meaning } = wordObj;

        // Create a question: show meaning, ask for word
        quizDiv.innerHTML = `
            <p>What is the word for: <strong>${meaning}</strong>?</p>
            <input type="text" id="vocab-answer" placeholder="Type your answer" />
            <button id="submit-vocab">Submit</button>
        `;

        document.getElementById('submit-vocab').addEventListener('click', () => {
            const answer = document.getElementById('vocab-answer').value.trim();
            if (answer.toLowerCase() === word.toLowerCase()) {
                feedbackDiv.innerHTML = 'Correct! Well done.';
                // Record progress
                app.progressTracker.recordProgress('Vocabulary', true);
            } else {
                feedbackDiv.innerHTML = `Incorrect. The correct word is "${word}".`;
                // Record progress
                app.progressTracker.recordProgress('Vocabulary', false);
            }
        });
    }

    renderGrammarSection() {
        this.clearSections();
        const section = this.sections.grammar;
        section.classList.add('active');
        section.innerHTML = `
            <h2>Grammar Exercises</h2>
            <p>Coming soon...</p>
        `;
    }

    displayGrammarPlaceholder() {
        // Placeholder for grammar exercises
    }

    renderPronunciationSection() {
        this.clearSections();
        const section = this.sections.pronunciation;
        section.classList.add('active');
        section.innerHTML = `
            <h2>Pronunciation Guides</h2>
            <p>Coming soon...</p>
        `;
    }

    displayPronunciationPlaceholder() {
        // Placeholder for pronunciation guides
    }

    renderProgressSection() {
        this.clearSections();
        const section = this.sections.progress;
        section.classList.add('active');
        section.innerHTML = `
            <h2>Your Progress</h2>
            <div id="progress-details"></div>
        `;
    }

    displayProgress(progressData) {
        const container = document.getElementById('progress-details');
        container.innerHTML = '';

        // For simplicity, show number of correct answers in vocabulary
        const vocabProgress = progressData['Vocabulary'] || { correct: 0, total: 0 };
        container.innerHTML += `
            <p>Vocabulary Correct Answers: ${vocabProgress.correct} / ${vocabProgress.total}</p>
        `;
    }
}

class ContentManager {
    constructor() {
        // For demo, static vocabulary data
        this.vocabularyData = [
            { word: 'Apple', meaning: 'A fruit that is red or green' },
            { word: 'Book', meaning: 'A set of written, printed, or blank pages fastened together' },
            { word: 'Car', meaning: 'A vehicle with four wheels used for transportation' },
            { word: 'Dog', meaning: 'A domesticated carnivorous mammal' },
            { word: 'Elephant', meaning: 'A large mammal with a trunk' }
        ];
    }

    fetchVocabulary() {
        // Simulate async fetch
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve(this.vocabularyData);
            }, 500);
        });
    }

    fetchGrammarExercises() {
        // Placeholder
        return Promise.resolve([]);
    }

    fetchPronunciationGuides() {
        // Placeholder
        return Promise.resolve([]);
    }
}

class ProgressTracker {
    constructor() {
        this.progressData = {}; // e.g., { Vocabulary: { correct: 0, total: 0 } }
        this.loadProgress();
    }

    loadProgress() {
        const data = localStorage.getItem('progressData');
        if (data) {
            this.progressData = JSON.parse(data);
        }
    }

    saveProgress() {
        localStorage.setItem('progressData', JSON.stringify(this.progressData));
    }

    recordProgress(module, isCorrect) {
        if (!this.progressData[module]) {
            this.progressData[module] = { correct: 0, total: 0 };
        }
        this.progressData[module].total += 1;
        if (isCorrect) {
            this.progressData[module].correct += 1;
        }
        this.saveProgress();
    }

    getProgress() {
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve(this.progressData);
            }, 200);
        });
    }
}

// Instantiate the app
const app = new App();