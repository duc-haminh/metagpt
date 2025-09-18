// script.js
class HangmanGame {
    constructor() {
        this.words = {
            easy: ['CAKE', 'FISH', 'BALL', 'TREE', 'DUCK'],
            medium: ['PIZZA', 'GARDEN', 'ROCKET', 'WINDOW'],
            hard: ['KEYBOARD', 'ELEPHANT', 'MOUNTAIN', 'ADVENTURE']
        };
        
        this.difficultySettings = {
            easy: { attempts: 8, wordLength: [4,5] },
            medium: { attempts: 6, wordLength: [6,7] },
            hard: { attempts: 5, wordLength: [8,20] }
        };

        this.currentGame = {
            word: '',
            guessedLetters: [],
            incorrectCount: 0,
            difficulty: 'easy',
            maxAttempts: 8,
            score: 0,
            highScores: JSON.parse(localStorage.getItem('hangmanHighScores')) || { easy: 0, medium: 0, hard: 0 }
        };

        this.initElements();
        this.setupEventListeners();
        this.newGame();
    }

    initElements() {
        this.wordDisplay = document.getElementById('word-display');
        this.incorrectLettersEl = document.getElementById('incorrect-letters');
        this.attemptsEl = document.getElementById('remaining-attempts');
        this.keyboardEl = document.getElementById('keyboard');
        this.hangmanParts = document.querySelectorAll('.hangman-part');
        this.difficultyBtns = document.querySelectorAll('.difficulty-btn');
        this.restartBtn = document.getElementById('restart-btn');
        this.playAgainBtn = document.getElementById('play-again-btn');
        this.gameOverEl = document.getElementById('game-over');
        this.highScoreEl = document.getElementById('high-score');
    }

    setupEventListeners() {
        document.addEventListener('keydown', (e) => this.handleKeyboardInput(e));
        this.keyboardEl.addEventListener('click', (e) => {
            if (e.target.tagName === 'BUTTON') this.handleGuess(e.target.textContent);
        });
        
        this.difficultyBtns.forEach(btn => {
            btn.addEventListener('click', () => this.setDifficulty(btn.dataset.difficulty));
        });

        this.restartBtn.addEventListener('click', () => this.newGame());
        this.playAgainBtn.addEventListener('click', () => this.newGame());
    }

    setDifficulty(difficulty) {
        this.currentGame.difficulty = difficulty;
        this.difficultyBtns.forEach(btn => 
            btn.classList.toggle('active', btn.dataset.difficulty === difficulty)
        );
        this.newGame();
    }

    newGame() {
        this.currentGame.word = this.selectWord();
        this.currentGame.guessedLetters = [];
        this.currentGame.incorrectCount = 0;
        this.currentGame.maxAttempts = this.difficultySettings[this.currentGame.difficulty].attempts;
        
        this.updateUI();
        this.gameOverEl.classList.add('hidden');
        this.createKeyboard();
        this.updateHangman();
        this.highScoreEl.textContent = this.currentGame.highScores[this.currentGame.difficulty];
    }

    selectWord() {
        const wordList = this.words[this.currentGame.difficulty];
        return wordList[Math.floor(Math.random() * wordList.length)];
    }

    handleKeyboardInput(e) {
        if (e.key.match(/^[a-z]$/i)) this.handleGuess(e.key.toUpperCase());
    }

    handleGuess(letter) {
        if (!this.isValidGuess(letter)) return;

        this.currentGame.guessedLetters.push(letter);
        
        if (!this.currentGame.word.includes(letter)) {
            this.currentGame.incorrectCount++;
            document.querySelector(`button[data-letter="${letter}"]`).classList.add('incorrect', 'shake');
        } else {
            document.querySelector(`button[data-letter="${letter}"]`).classList.add('correct', 'bounce');
        }

        this.checkGameState();
        this.updateUI();
    }

    isValidGuess(letter) {
        return letter.length === 1 &&
               /^[A-Z]$/.test(letter) &&
               !this.currentGame.guessedLetters.includes(letter) &&
               this.currentGame.incorrectCount < this.currentGame.maxAttempts &&
               !this.isGameOver();
    }

    checkGameState() {
        if (this.isWin()) this.handleGameOver(true);
        else if (this.isLose()) this.handleGameOver(false);
    }

    isWin() {
        return [...this.currentGame.word].every(l => this.currentGame.guessedLetters.includes(l));
    }

    isLose() {
        return this.currentGame.incorrectCount >= this.currentGame.maxAttempts;
    }

    isGameOver() {
        return this.isWin() || this.isLose();
    }

    handleGameOver(isWin) {
        this.updateScore(isWin);
        this.gameOverEl.classList.remove('hidden');
        this.gameOverEl.querySelector('.game-over-text').textContent = 
            isWin ? 'Congratulations! You won!' : 'Game Over! Try again!';
    }

    updateScore(isWin) {
        if (isWin) {
            const score = this.calculateScore();
            if (score > this.currentGame.highScores[this.currentGame.difficulty]) {
                this.currentGame.highScores[this.currentGame.difficulty] = score;
                localStorage.setItem('hangmanHighScores', JSON.stringify(this.currentGame.highScores));
                this.highScoreEl.textContent = score;
            }
        }
    }

    calculateScore() {
        const base = this.currentGame.word.length * 10;
        const multiplier = (this.currentGame.maxAttempts - this.currentGame.incorrectCount) * 
                          (this.currentGame.difficulty === 'easy' ? 1 : 
                           this.currentGame.difficulty === 'medium' ? 1.5 : 2);
        return Math.round(base * multiplier);
    }

    updateUI() {
        this.wordDisplay.textContent = this.getMaskedWord();
        this.incorrectLettersEl.textContent = this.getIncorrectLetters().join(' ');
        this.attemptsEl.textContent = this.currentGame.maxAttempts - this.currentGame.incorrectCount;
        this.updateHangman();
    }

    getMaskedWord() {
        return [...this.currentGame.word].map(l => 
            this.currentGame.guessedLetters.includes(l) ? l : '_'
        ).join(' ');
    }

    getIncorrectLetters() {
        return this.currentGame.guessedLetters.filter(l => 
            !this.currentGame.word.includes(l)
        );
    }

    updateHangman() {
        this.hangmanParts.forEach((part, index) => {
            part.style.opacity = index < this.currentGame.incorrectCount ? 1 : 0;
        });
    }

    createKeyboard() {
        this.keyboardEl.innerHTML = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
            .split('')
            .map(letter => `
                <button data-letter="${letter}" 
                    ${this.currentGame.guessedLetters.includes(letter) ? 'disabled' : ''}
                    ${this.isGameOver() ? 'disabled' : ''}>
                    ${letter}
                </button>
            `).join('');
    }
}

// Initialize game
const game = new HangmanGame();