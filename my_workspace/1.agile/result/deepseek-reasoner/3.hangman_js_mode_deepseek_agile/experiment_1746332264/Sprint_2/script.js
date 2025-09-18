// script.js
class WordSelector {
    constructor() {
        this.wordBank = [
            'JAVASCRIPT', 'PYTHON', 'JAVA', 'RUBY', 'SWIFT',
            'KOTLIN', 'TYPESCRIPT', 'GO', 'RUST', 'PHP',
            'HTML', 'CSS', 'REACT', 'ANGULAR', 'VUE',
            'NODE', 'EXPRESS', 'MONGODB', 'SQL', 'POSTGRES'
        ];
    }

    selectWord() {
        return this.wordBank[Math.floor(Math.random() * this.wordBank.length)];
    }
}

class GameManager {
    constructor() {
        this.wordSelector = new WordSelector();
        this.resetGame();
    }

    resetGame() {
        this.selectedWord = this.wordSelector.selectWord();
        this.guessedLetters = new Set();
        this.remainingAttempts = 6;
        this.score = parseInt(localStorage.getItem('hangmanScore')) || 0;
        this.gameOver = false;
    }

    processGuess(letter) {
        if (this.gameOver || this.guessedLetters.has(letter)) return;

        this.guessedLetters.add(letter);
        
        if (!this.selectedWord.includes(letter)) {
            this.remainingAttempts--;
        }

        const win = this.checkWin();
        const loss = this.checkLoss();
        
        if (win) {
            this.score += this.selectedWord.length;
            localStorage.setItem('hangmanScore', this.score);
        }

        this.gameOver = win || loss;
        return { win, loss };
    }

    checkWin() {
        return [...this.selectedWord].every(l => this.guessedLetters.has(l));
    }

    checkLoss() {
        return this.remainingAttempts <= 0;
    }

    getMaskedWord() {
        return [...this.selectedWord].map(l => 
            this.guessedLetters.has(l) ? l : '_'
        ).join(' ');
    }
}

class GameUI {
    constructor() {
        this.gameManager = new GameManager();
        this.keyboard = document.getElementById('keyboard');
        this.wordDisplay = document.getElementById('wordDisplay');
        this.attemptsCounter = document.getElementById('attemptsCounter');
        this.scoreDisplay = document.getElementById('scoreDisplay');
        this.message = document.getElementById('message');
        this.resetBtn = document.getElementById('resetBtn');

        this.createKeyboard();
        this.setupEventListeners();
        this.updateDisplay();
    }

    createKeyboard() {
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach(letter => {
            const btn = document.createElement('button');
            btn.className = 'key-btn';
            btn.textContent = letter;
            btn.dataset.letter = letter;
            this.keyboard.appendChild(btn);
        });
    }

    setupEventListeners() {
        this.keyboard.addEventListener('click', (e) => {
            if (e.target.tagName === 'BUTTON') {
                this.handleGuess(e.target.dataset.letter);
            }
        });

        this.resetBtn.addEventListener('click', () => {
            this.gameManager.resetGame();
            this.updateDisplay();
            this.message.textContent = '';
        });
    }

    handleGuess(letter) {
        if (this.gameManager.gameOver) return;

        const result = this.gameManager.processGuess(letter);
        this.updateDisplay();

        const btn = [...this.keyboard.children].find(
            b => b.dataset.letter === letter
        );
        
        btn.classList.add(
            this.gameManager.selectedWord.includes(letter) ? 'correct' : 'incorrect',
            'used'
        );

        if (result) {
            if (result.win) {
                this.message.textContent = `Congratulations! The word was ${this.gameManager.selectedWord}`;
            } else if (result.loss) {
                this.message.textContent = `Game Over! The word was ${this.gameManager.selectedWord}`;
            }
        }
    }

    updateDisplay() {
        this.wordDisplay.textContent = this.gameManager.getMaskedWord();
        this.attemptsCounter.textContent = this.gameManager.remainingAttempts;
        this.scoreDisplay.textContent = this.gameManager.score;
        
        this.keyboard.querySelectorAll('button').forEach(btn => {
            btn.disabled = this.gameManager.guessedLetters.has(btn.dataset.letter) ||
                          this.gameManager.gameOver;
        });

        this.resetBtn.textContent = this.gameManager.gameOver ? 'Play Again' : 'New Game';
    }
}

// Initialize game
new GameUI();