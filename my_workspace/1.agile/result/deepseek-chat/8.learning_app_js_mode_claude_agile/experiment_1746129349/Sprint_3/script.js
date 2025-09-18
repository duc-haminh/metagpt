// script.js
// Basic App Structure
document.addEventListener('DOMContentLoaded', function() {
    // Navigation
    const navItems = document.querySelectorAll('.sidebar li');
    navItems.forEach(item => {
        item.addEventListener('click', function() {
            navItems.forEach(i => i.classList.remove('active'));
            this.classList.add('active');
            // In a full implementation, this would switch sections
        });
    });

    // Vocabulary Module
    class VocabularyModule {
        constructor() {
            this.words = [
                {
                    word: "apple",
                    definition: "A round fruit with red, green, or yellow skin",
                    example: "I eat an apple every morning.",
                    audio: "apple.mp3"
                },
                {
                    word: "book",
                    definition: "A written or printed work consisting of pages",
                    example: "I'm reading an interesting book.",
                    audio: "book.mp3"
                }
            ];
            this.currentWordIndex = 0;
            this.userProgress = {};
            this.init();
        }

        init() {
            this.loadProgress();
            this.displayCurrentWord();
            this.setupEventListeners();
        }

        displayCurrentWord() {
            const currentWord = this.words[this.currentWordIndex];
            document.querySelector('.word-display').textContent = currentWord.word;
            document.querySelector('.definition').textContent = currentWord.definition;
            document.querySelector('.example').textContent = currentWord.example;
            
            // Reset flashcard to front
            document.querySelector('.flashcard').classList.remove('flipped');
        }

        setupEventListeners() {
            // Flashcard controls
            document.querySelector('.flip-btn').addEventListener('click', () => {
                document.querySelector('.flashcard').classList.toggle('flipped');
            });

            document.querySelector('.known-btn').addEventListener('click', () => {
                this.updateProgress(true);
                this.nextWord();
            });

            document.querySelector('.unknown-btn').addEventListener('click', () => {
                this.updateProgress(false);
                this.nextWord();
            });

            // Audio button
            document.querySelector('.audio-button').addEventListener('click', () => {
                // In a full implementation, this would play the audio
                console.log("Playing audio for:", this.words[this.currentWordIndex].word);
            });
        }

        updateProgress(knowsWord) {
            const word = this.words[this.currentWordIndex].word;
            this.userProgress[word] = knowsWord ? 100 : 0;
            this.saveProgress();
            this.updateProgressDisplay();
        }

        nextWord() {
            this.currentWordIndex = (this.currentWordIndex + 1) % this.words.length;
            this.displayCurrentWord();
        }

        saveProgress() {
            localStorage.setItem('vocabularyProgress', JSON.stringify(this.userProgress));
        }

        loadProgress() {
            const savedProgress = localStorage.getItem('vocabularyProgress');
            this.userProgress = savedProgress ? JSON.parse(savedProgress) : {};
        }

        updateProgressDisplay() {
            const progressValues = Object.values(this.userProgress);
            const masteredCount = progressValues.filter(score => score === 100).length;
            const totalLearned = progressValues.length;
            const percentage = totalLearned > 0 ? Math.round((masteredCount / totalLearned) * 100) : 0;
            
            document.querySelector('.progress-fill').style.width = `${percentage}%`;
            document.querySelector('.progress-text').textContent = `${percentage}% mastered`;
        }
    }

    // Initialize the app
    new VocabularyModule();
});