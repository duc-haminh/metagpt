// script.js
class GameController {
    constructor() {
        this.wordSelector = new WordSelector();
        this.ui = new UI();
        this.statistics = new Statistics();
        this.maxIncorrectGuesses = 6;
        this.incorrectGuesses = 0;
        this.currentWord = '';
        this.guessedLetters = [];
        this.state = 'start';
        this.init();
    }

    init() {
        this.ui.renderScore(this.statistics.getStatistics());
        this.ui.displayMessage("Press Start to Play!");
        this.ui.addPlayAgainButtonListener(() => this.resetGame());
        this.ui.addKeyboardListener((letter) => this.makeGuess(letter));
        this.ui.addStartButtonListener(() => this.startGame());
    }

    startGame() {
        this.currentWord = this.wordSelector.getRandomWord();
        this.incorrectGuesses = 0;
        this.guessedLetters = [];
        this.state = 'playing';
        this.ui.updateGameState(this.state);
        this.ui.renderWord(this.currentWord, this.guessedLetters);
        this.ui.updateHangman(this.incorrectGuesses);
        this.ui.displayMessage("Guess a letter!");
    }

    makeGuess(letter) {
        if (this.state !== 'playing' || this.guessedLetters.includes(letter)) return;

        this.guessedLetters.push(letter);
        if (!this.currentWord.includes(letter)) {
            this.incorrectGuesses++;
            this.ui.updateHangman(this.incorrectGuesses);
        }

        this.ui.renderWord(this.currentWord, this.guessedLetters);
        this.checkWinCondition();
        this.checkLoseCondition();
    }

    checkWinCondition() {
        if (this.currentWord.split('').every(letter => this.guessedLetters.includes(letter))) {
            this.state = 'win';
            this.ui.updateGameState(this.state);
            this.statistics.trackScore(true);
            this.ui.renderScore(this.statistics.getStatistics());
            this.ui.displayMessage("You win! The word was: " + this.currentWord);
            this.ui.showPlayAgainButton();
        }
    }

    checkLoseCondition() {
        if (this.incorrectGuesses >= this.maxIncorrectGuesses) {
            this.state = 'lose';
            this.ui.updateGameState(this.state);
            this.statistics.trackScore(false);
            this.ui.renderScore(this.statistics.getStatistics());
            this.ui.displayMessage("You lose! The word was: " + this.currentWord);
            this.ui.showPlayAgainButton();
        }
    }

    resetGame() {
        this.state = 'start';
        this.ui.updateGameState(this.state);
        this.ui.hidePlayAgainButton();
        this.startGame();
    }
}

class WordSelector {
    constructor() {
        this.words = [
            "javascript", "hangman", "programming", "developer", "code", "function", "variable"
        ];
    }

    getRandomWord() {
        return this.words[Math.floor(Math.random() * this.words.length)];
    }
}

class UI {
    constructor() {
        this.gameArea = document.getElementById('game-area');
        this.hangmanDisplay = document.getElementById('hangman-display');
        this.scoreArea = document.getElementById('score-area');
        this.gameStateIndicator = document.getElementById('game-state-indicator');
        this.playAgainButton = document.getElementById('play-again-button');
        this.onscreenKeyboard = document.getElementById('onscreen-keyboard');
        this.createKeyboard();
    }

    createKeyboard() {
        const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
        letters.split('').forEach(letter => {
            const button = document.createElement('button');
            button.innerText = letter;
            button.addEventListener('click', () => {
                this.handleKeyboardInput(letter.toLowerCase());
            });
            this.onscreenKeyboard.appendChild(button);
        });
    }

    handleKeyboardInput(letter) {
        if (this.keyboardListener) {
            this.keyboardListener(letter);
        }
    }

    addKeyboardListener(callback) {
        this.keyboardListener = callback;
    }

    addStartButtonListener(callback) {
        const startButton = document.createElement('button');
        startButton.innerText = 'Start';
        startButton.addEventListener('click', callback);
        this.onscreenKeyboard.appendChild(startButton);
    }

    renderWord(word, guessedLetters) {
        this.gameArea.innerHTML = word.split('').map(letter => guessedLetters.includes(letter) ? letter : '_').join(' ');
    }

    updateHangman(incorrectGuesses) {
        this.hangmanDisplay.innerHTML = 'Incorrect Guesses: ' + incorrectGuesses;
    }

    displayMessage(message) {
        this.gameStateIndicator.innerText = message;
    }

    updateGameState(state) {
        this.gameStateIndicator.innerText = state.charAt(0).toUpperCase() + state.slice(1);
    }

    renderScore(score) {
        this.scoreArea.innerText = `Wins: ${score.wins} | Losses: ${score.losses}`;
    }

    showPlayAgainButton() {
        this.playAgainButton.style.display = 'block';
    }

    hidePlayAgainButton() {
        this.playAgainButton.style.display = 'none';
    }

    addPlayAgainButtonListener(callback) {
        this.playAgainButton.addEventListener('click', callback);
    }
}

class Statistics {
    constructor() {
        this.wins = 0;
        this.losses = 0;
    }

    trackScore(isWin) {
        if (isWin) {
            this.wins++;
        } else {
            this.losses++;
        }
    }

    getStatistics() {
        return {
            wins: this.wins,
            losses: this.losses
        };
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new GameController();
});