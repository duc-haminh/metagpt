// script.js

// Game class manages game state and logic
class Game {
    constructor() {
        this.maxWrongGuesses = 6;
        this.resetStatistics();
        this.categories = {
            animals: ['elephant', 'giraffe', 'lion', 'tiger', 'zebra', 'monkey', 'kangaroo', 'panda', 'bear', 'wolf'],
            fruits: ['apple', 'banana', 'orange', 'grape', 'watermelon', 'strawberry', 'kiwi', 'pineapple', 'mango', 'pear'],
            countries: ['canada', 'brazil', 'india', 'germany', 'australia', 'japan', 'france', 'italy', 'mexico', 'egypt']
        };
        this.currentWord = '';
        this.guessedLetters = new Set();
        this.wrongGuesses = 0;
        this.currentState = 'start'; // start, playing, win, lose
        this.ui = new UI(this);
        this.wordSelector = new WordSelector(this.categories);
        this.statistics = new Statistics();
        this.hangmanVisual = new HangmanVisual('hangmanCanvas');
        this.bindEvents();
        this.loadStatistics();
        this.updateStatsDisplay();
        this.ui.renderKeyboard();
        this.ui.updateWordDisplay();
        this.hangmanVisual.reset();
    }

    resetStatistics() {
        this.wins = 0;
        this.losses = 0;
    }

    loadStatistics() {
        const stats = localStorage.getItem('hangmanStats');
        if (stats) {
            const parsed = JSON.parse(stats);
            this.wins = parsed.wins || 0;
            this.losses = parsed.losses || 0;
        }
    }

    saveStatistics() {
        localStorage.setItem('hangmanStats', JSON.stringify({ wins: this.wins, losses: this.losses }));
    }

    updateStatsDisplay() {
        document.getElementById('wins').textContent = `Wins: ${this.wins}`;
        document.getElementById('losses').textContent = `Losses: ${this.losses}`;
        document.getElementById('guesses').textContent = `Remaining Guesses: ${this.maxWrongGuesses - this.wrongGuesses}`;
    }

    bindEvents() {
        document.getElementById('restartBtn').addEventListener('click', () => this.startNewGame());
        document.getElementById('category').addEventListener('change', () => this.startNewGame());
        document.addEventListener('keydown', (e) => {
            if (this.currentState === 'playing' && /^[a-zA-Z]$/.test(e.key)) {
                this.handleGuess(e.key.toLowerCase());
            }
        });
    }

    startNewGame() {
        this.currentState = 'start';
        this.guessedLetters.clear();
        this.wrongGuesses = 0;
        this.hangmanVisual.reset();
        this.updateStatsDisplay();
        const categorySelect = document.getElementById('category');
        const selectedCategory = categorySelect.value;
        this.currentWord = this.wordSelector.getWord(selectedCategory);
        this.ui.updateWordDisplay();
        this.ui.renderKeyboard();
        this.ui.showMessage('');
        this.currentState = 'playing';
    }

    handleGuess(letter) {
        if (this.currentState !== 'playing') return;
        if (this.guessedLetters.has(letter)) return;
        this.guessedLetters.add(letter);
        this.ui.renderKeyboard();
        if (this.currentWord.includes(letter)) {
            this.ui.updateWordDisplay();
            if (this.checkWin()) {
                this.currentState = 'win';
                this.wins++;
                this.saveStatistics();
                this.updateStatsDisplay();
                this.ui.showMessage('Congratulations! You won! 🎉');
            }
        } else {
            this.wrongGuesses++;
            this.hangmanVisual.draw(this.wrongGuesses);
            this.updateStatsDisplay();
            if (this.checkLose()) {
                this.currentState = 'lose';
                this.losses++;
                this.saveStatistics();
                this.updateStatsDisplay();
                this.ui.showMessage(`Game Over! The word was: ${this.currentWord}`);
                this.revealWord();
            }
        }
    }

    checkWin() {
        for (let ch of this.currentWord) {
            if (ch === ' ') continue;
            if (!this.guessedLetters.has(ch)) return false;
        }
        return true;
    }

    checkLose() {
        return this.wrongGuesses >= this.maxWrongGuesses;
    }

    revealWord() {
        this.ui.updateWordDisplay(true);
    }
}

// WordSelector class manages word selection
class WordSelector {
    constructor(categories) {
        this.categories = categories;
        this.allWords = Object.values(categories).flat();
    }

    getWord(category) {
        if (category === 'random') {
            const index = Math.floor(Math.random() * this.allWords.length);
            return this.allWords[index];
        } else if (this.categories[category]) {
            const words = this.categories[category];
            const index = Math.floor(Math.random() * words.length);
            return words[index];
        } else {
            // fallback to random
            const index = Math.floor(Math.random() * this.allWords.length);
            return this.allWords[index];
        }
    }
}

// UI class manages rendering and user interactions
class UI {
    constructor(game) {
        this.game = game;
        this.wordDisplay = document.getElementById('wordDisplay');
        this.messageDiv = document.getElementById('message');
        this.keyboardContainer = document.getElementById('keyboard');
        this.createKeyboard();
    }

    createKeyboard() {
        const alphabet = 'abcdefghijklmnopqrstuvwxyz'.split('');
        this.keyboardButtons = {};
        this.keyboardContainer.innerHTML = '';
        alphabet.forEach(letter => {
            const btn = document.createElement('button');
            btn.textContent = letter;
            btn.setAttribute('aria-label', `Guess letter ${letter}`);
            btn.addEventListener('click', () => {
                this.game.handleGuess(letter);
            });
            this.keyboardContainer.appendChild(btn);
            this.keyboardButtons[letter] = btn;
        });
    }

    renderKeyboard() {
        for (let letter in this.keyboardButtons) {
            const btn = this.keyboardButtons[letter];
            if (this.game.guessedLetters.has(letter)) {
                btn.disabled = true;
            } else {
                btn.disabled = false;
            }
        }
    }

    updateWordDisplay(revealAll = false) {
        const display = [];
        for (let ch of this.game.currentWord) {
            if (ch === ' ') {
                display.push(' ');
            } else if (this.game.guessedLetters.has(ch) || revealAll) {
                display.push(ch);
            } else {
                display.push('_');
            }
        }
        this.wordDisplay.textContent = display.join(' ');
    }

    showMessage(msg) {
        this.messageDiv.textContent = msg;
    }
}

// HangmanVisual class manages drawing the hangman figure
class HangmanVisual {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.reset();
    }

    reset() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.drawBase();
    }

    draw(stage) {
        switch(stage) {
            case 1:
                this.drawGallows();
                break;
            case 2:
                this.drawHead();
                break;
            case 3:
                this.drawBody();
                break;
            case 4:
                this.drawLeftArm();
                break;
            case 5:
                this.drawRightArm();
                break;
            case 6:
                this.drawLeftLeg();
                break;
            case 7:
                this.drawRightLeg();
                break;
            default:
                break;
        }
    }

    drawBase() {
        // optional: draw base or initial setup
    }

    drawGallows() {
        const ctx = this.ctx;
        ctx.lineWidth = 4;
        ctx.strokeStyle = '#000';

        // base
        ctx.beginPath();
        ctx.moveTo(20, this.canvas.height - 20);
        ctx.lineTo(180, this.canvas.height - 20);
        ctx.stroke();

        // vertical pole
        ctx.beginPath();
        ctx.moveTo(50, this.canvas.height - 20);
        ctx.lineTo(50, 20);
        ctx.stroke();

        // top beam
        ctx.beginPath();
        ctx.moveTo(50, 20);
        ctx.lineTo(130, 20);
        ctx.stroke();

        // rope
        ctx.beginPath();
        ctx.moveTo(130, 20);
        ctx.lineTo(130, 50);
        ctx.stroke();
    }

    drawHead() {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.arc(130, 70, 20, 0, Math.PI * 2);
        ctx.stroke();
    }

    drawBody() {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.moveTo(130, 90);
        ctx.lineTo(130, 150);
        ctx.stroke();
    }

    drawLeftArm() {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.moveTo(130, 100);
        ctx.lineTo(100, 130);
        ctx.stroke();
    }

    drawRightArm() {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.moveTo(130, 100);
        ctx.lineTo(160, 130);
        ctx.stroke();
    }

    drawLeftLeg() {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.moveTo(130, 150);
        ctx.lineTo(100, 180);
        ctx.stroke();
    }

    drawRightLeg() {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.moveTo(130, 150);
        ctx.lineTo(160, 180);
        ctx.stroke();
    }
}

// Statistics class manages persisting and displaying stats
class Statistics {
    constructor() {
        this.load();
    }

    load() {
        const stats = localStorage.getItem('hangmanStats');
        if (stats) {
            const parsed = JSON.parse(stats);
            this.wins = parsed.wins || 0;
            this.losses = parsed.losses || 0;
        } else {
            this.wins = 0;
            this.losses = 0;
        }
    }

    save() {
        localStorage.setItem('hangmanStats', JSON.stringify({ wins: this.wins, losses: this.losses }));
    }

    update(win) {
        if (win) {
            this.wins++;
        } else {
            this.losses++;
        }
        this.save();
    }

    display() {
        // optional: implement if needed
    }
}

// Initialize game
window.onload = () => {
    const game = new Game();
};