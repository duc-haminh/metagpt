// script.js
class WordSelection {
    constructor() {
        this.wordBank = [
            'javascript', 'programming', 'hangman', 
            'developer', 'computer', 'algorithm'
        ];
    }

    getRandomWord() {
        return this.wordBank[Math.floor(Math.random() * this.wordBank.length)];
    }
}

class GameState {
    constructor() {
        this.wordSelection = new WordSelection();
        this.resetGame();
    }

    resetGame() {
        this.currentWord = this.wordSelection.getRandomWord();
        this.guessedLetters = [];
        this.remainingAttempts = 6;
        this.gameStatus = 'playing';
    }

    guessLetter(letter) {
        if (this.gameStatus !== 'playing' || this.guessedLetters.includes(letter)) return;

        this.guessedLetters.push(letter);
        if (!this.currentWord.includes(letter)) {
            this.remainingAttempts--;
        }

        this.updateGameStatus();
    }

    updateGameStatus() {
        if (this.remainingAttempts <= 0) {
            this.gameStatus = 'lost';
        } else if (this.getWordState().indexOf('_') === -1) {
            this.gameStatus = 'won';
        }
    }

    getWordState() {
        return this.currentWord
            .split('')
            .map(letter => this.guessedLetters.includes(letter) ? letter : '_')
            .join(' ');
    }
}

class UserInterface {
    constructor() {
        this.gameState = new GameState();
        this.keyboard = document.getElementById('keyboard');
        this.wordDisplay = document.getElementById('word-display');
        this.attemptsDisplay = document.getElementById('attempts');
        this.guessedLettersDisplay = document.getElementById('guessed-letters');
        this.resetButton = document.getElementById('reset');

        this.initKeyboard();
        this.resetButton.addEventListener('click', () => this.resetGame());
        this.updateUI();
    }

    initKeyboard() {
        'abcdefghijklmnopqrstuvwxyz'.split('').forEach(letter => {
            const key = document.createElement('button');
            key.className = 'key';
            key.textContent = letter;
            key.addEventListener('click', () => this.handleGuess(letter));
            this.keyboard.appendChild(key);
        });
    }

    handleGuess(letter) {
        if (this.gameState.gameStatus !== 'playing') return;

        this.gameState.guessLetter(letter);
        this.updateUI();
    }

    updateUI() {
        // Update word display
        this.wordDisplay.textContent = this.gameState.getWordState();

        // Update attempts
        this.attemptsDisplay.textContent = this.gameState.remainingAttempts;

        // Update guessed letters
        this.guessedLettersDisplay.textContent = this.gameState.guessedLetters.join(', ');

        // Update keyboard
        document.querySelectorAll('.key').forEach(key => {
            if (this.gameState.guessedLetters.includes(key.textContent)) {
                key.classList.add('used');
                key.disabled = true;
            }
        });

        // Handle game end
        if (this.gameState.gameStatus === 'won') {
            alert('Congratulations! You won!');
        } else if (this.gameState.gameStatus === 'lost') {
            alert(`Game over! The word was: ${this.gameState.currentWord}`);
        }
    }

    resetGame() {
        this.gameState.resetGame();
        document.querySelectorAll('.key').forEach(key => {
            key.classList.remove('used');
            key.disabled = false;
        });
        this.updateUI();
    }
}

// Initialize the game
new UserInterface();