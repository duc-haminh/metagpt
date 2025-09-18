// script.js
class GameManager {
    constructor() {
        this.wordSelector = new WordSelector();
        this.uiManager = new UIManager();
        this.statsTracker = new StatsTracker();
        this.inputHandler = new InputHandler(this.processGuess.bind(this));
        
        this.currentWord = '';
        this.guessedLetters = [];
        this.mistakes = 0;
        this.maxMistakes = 6;
        this.gameStatus = 'initialization';
        
        this.init();
    }

    init() {
        this.statsTracker.loadFromLocalStorage();
        this.inputHandler.registerKeyListeners();
        this.setupEventListeners();
        this.startNewGame();
    }

    startNewGame() {
        const category = document.getElementById('categorySelect').value;
        this.currentWord = this.wordSelector.getRandomWord(category).toUpperCase();
        this.guessedLetters = [];
        this.mistakes = 0;
        this.gameStatus = 'active';
        
        this.uiManager.updateWordDisplay(this.currentWord, this.guessedLetters);
        this.uiManager.toggleKeyboard(true);
        this.uiManager.resetHangman();
    }

    processGuess(letter) {
        if (!this.gameStatus === 'active' || this.guessedLetters.includes(letter)) return;

        this.guessedLetters.push(letter);
        
        if (!this.currentWord.includes(letter)) {
            this.mistakes++;
            this.uiManager.updateHangman(this.mistakes);
        } else {
            this.uiManager.animateCorrectGuess(letter);
        }

        this.checkGameConditions();
        this.uiManager.updateWordDisplay(this.currentWord, this.guessedLetters);
    }

    checkGameConditions() {
        if (this.mistakes >= this.maxMistakes) {
            this.endGame('lose');
            return;
        }

        if ([...new Set(this.currentWord)].every(l => this.guessedLetters.includes(l))) {
            this.endGame('win');
        }
    }

    endGame(result) {
        this.gameStatus = result;
        this.uiManager.toggleKeyboard(false);
        this.uiManager.showGameOver(result, this.currentWord);
        this.statsTracker.updateStats(result);
    }

    setupEventListeners() {
        document.getElementById('playAgain').addEventListener('click', () => this.startNewGame());
        document.getElementById('statsButton').addEventListener('click', () => this.uiManager.showStats());
        document.querySelectorAll('.closeModal').forEach(btn => 
            btn.addEventListener('click', () => this.uiManager.closeModals())
        );
    }
}

class WordSelector {
    constructor() {
        this.categories = new Map([
            ['animals', ['ELEPHANT', 'GIRAFFE', 'KANGAROO', 'PENGUIN']],
            ['countries', ['CANADA', 'BRAZIL', 'JAPAN', 'AUSTRALIA']],
            ['programming', ['FUNCTION', 'VARIABLE', 'DATABASE', 'ALGORITHM']],
            ['movies', ['INCEPTION', 'TITANIC', 'AVATAR', 'JURASSIC']]
        ]);
    }

    getRandomWord(category) {
        if (category === 'custom') return this.getCustomWord();
        const words = this.categories.get(category);
        return words[Math.floor(Math.random() * words.length)];
    }

    getCustomWord() {
        // In real implementation: fetch from user input
        return 'CUSTOMWORD';
    }
}

class UIManager {
    constructor() {
        this.hangmanParts = document.querySelectorAll('#hangmanParts > *');
        this.virtualKeyboard = document.getElementById('virtualKeyboard');
        this.initVirtualKeyboard();
    }

    updateWordDisplay(word, guessedLetters) {
        const display = word.split('').map(letter => 
            guessedLetters.includes(letter) ? letter : '_'
        ).join(' ');
        
        document.getElementById('wordDisplay').innerHTML = display.split('').map(l => 
            `<span>${l === '_' ? '&nbsp;' : l}</span>`
        ).join('');
    }

    updateHangman(mistakes) {
        this.hangmanParts[mistakes - 1].style.display = 'block';
    }

    resetHangman() {
        this.hangmanParts.forEach(part => part.style.display = 'none');
    }

    toggleKeyboard(enable) {
        document.querySelectorAll('.keyboard-btn').forEach(btn => {
            btn.disabled = !enable || btn.disabled;
        });
    }

    animateCorrectGuess(letter) {
        const buttons = [...document.querySelectorAll('.keyboard-btn')];
        const btn = buttons.find(b => b.textContent === letter);
        btn.classList.add('correct-pulse');
        setTimeout(() => btn.classList.remove('correct-pulse'), 200);
    }

    showGameOver(result, word) {
        const modal = document.getElementById('gameOverModal');
        document.getElementById('gameResult').textContent = 
            result === 'win' ? 'You Won! 🎉' : 'Game Over 💀';
        document.getElementById('correctWord').textContent = word;
        modal.style.display = 'flex';
    }

    showStats() {
        const modal = document.getElementById('statsModal');
        document.getElementById('statWins').textContent = this.statsTracker.wins;
        document.getElementById('statLosses').textContent = this.statsTracker.losses;
        document.getElementById('statStreak').textContent = this.statsTracker.streak;
        modal.style.display = 'flex';
    }

    closeModals() {
        document.querySelectorAll('.modal').forEach(m => m.style.display = 'none');
    }

    initVirtualKeyboard() {
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').forEach(letter => {
            const btn = document.createElement('button');
            btn.className = 'keyboard-btn';
            btn.textContent = letter;
            btn.addEventListener('click', () => {
                btn.disabled = true;
                document.dispatchEvent(new CustomEvent('guess', { detail: letter }));
            });
            this.virtualKeyboard.appendChild(btn);
        });
    }
}

class StatsTracker {
    constructor() {
        this.wins = 0;
        this.losses = 0;
        this.streak = 0;
    }

    loadFromLocalStorage() {
        const stats = JSON.parse(localStorage.getItem('hangmanStats')) || {};
        this.wins = stats.wins || 0;
        this.losses = stats.losses || 0;
        this.streak = stats.streak || 0;
    }

    saveToLocalStorage() {
        localStorage.setItem('hangmanStats', JSON.stringify({
            wins: this.wins,
            losses: this.losses,
            streak: this.streak
        }));
    }

    updateStats(result) {
        if (result === 'win') {
            this.wins++;
            this.streak++;
        } else {
            this.losses++;
            this.streak = 0;
        }
        this.saveToLocalStorage();
    }
}

class InputHandler {
    constructor(guessCallback) {
        this.physicalEnabled = true;
        this.guessCallback = guessCallback;
    }

    registerKeyListeners() {
        document.addEventListener('keydown', (e) => {
            if (!this.physicalEnabled) return;
            const letter = e.key.toUpperCase();
            if (/^[A-Z]$/.test(letter)) this.handleGuess(letter);
        });

        document.addEventListener('guess', (e) => this.handleGuess(e.detail));
    }

    handleGuess(letter) {
        const btn = [...document.querySelectorAll('.keyboard-btn')]
            .find(b => b.textContent === letter);
        if (btn) btn.disabled = true;
        this.guessCallback(letter);
    }
}

// Initialize the game
new GameManager();