// script.js
const wordBank = ["apple", "banana", "cherry", "date", "fig", "grape", "kiwi", "lemon", "mango", "nectarine", 
                  "orange", "papaya", "quince", "raspberry", "strawberry", "tangerine", "ugli", "vanilla", 
                  "watermelon", "xigua", "yam", "zucchini", "avocado", "blueberry", "cantaloupe", "dragonfruit", 
                  "elderberry", "feijoa", "gooseberry", "honeydew", "jackfruit", "kumquat", "lime", "mulberry", 
                  "nectar", "olive", "peach", "pear", "plum", "pomegranate", "rhubarb", "soursop", "tamarind", 
                  "ugli fruit", "valencia orange", "white currant", "yellow passion fruit", "ziziphus"];

class GameController {
    constructor() {
        this.word = '';
        this.guessedLetters = [];
        this.remainingAttempts = 6;
        this.score = 0;
        this.wordSelector = new WordSelector();
        this.ui = new UI();
    }

    startGame() {
        this.word = this.wordSelector.selectRandomWord();
        this.guessedLetters = [];
        this.remainingAttempts = 6;
        this.ui.displayWord(this.getCurrentState());
        this.ui.updateAttempts(this.remainingAttempts);
        this.ui.showGuessedLetters(this.guessedLetters);
        this.ui.updateScore(this.score);
    }

    guessLetter(letter) {
        if (!this.guessedLetters.includes(letter) && this.remainingAttempts > 0) {
            this.guessedLetters.push(letter);
            if (!this.word.includes(letter)) {
                this.remainingAttempts--;
            }
            this.updateGameState();
        }
    }

    updateGameState() {
        this.ui.displayWord(this.getCurrentState());
        this.ui.updateAttempts(this.remainingAttempts);
        this.ui.showGuessedLetters(this.guessedLetters);
        if (this.isGameWon()) {
            this.score += 10; // Increment score for winning
            this.ui.updateScore(this.score);
            this.ui.showFeedback("You won!");
        } else if (this.remainingAttempts === 0) {
            this.ui.showFeedback("You lost! The word was: " + this.word);
        }
    }

    getCurrentState() {
        return this.word.split('').map(letter => this.guessedLetters.includes(letter) ? letter : '_').join(' ');
    }

    isGameWon() {
        return this.word.split('').every(letter => this.guessedLetters.includes(letter));
    }

    resetGame() {
        this.startGame();
    }

    getScore() {
        return this.score;
    }
}

class WordSelector {
    selectRandomWord() {
        const randomIndex = Math.floor(Math.random() * wordBank.length);
        return wordBank[randomIndex];
    }
}

class UI {
    displayWord(word) {
        document.getElementById('word-display').innerText = word;
    }

    updateAttempts(attempts) {
        document.getElementById('remaining-attempts').innerText = attempts;
    }

    showGuessedLetters(letters) {
        document.getElementById('guessed-letters-list').innerText = letters.join(', ');
    }

    updateScore(score) {
        document.getElementById('score-value').innerText = score;
    }

    showFeedback(message) {
        alert(message);
    }
}

const gameController = new GameController();
document.getElementById('reset-button').addEventListener('click', () => gameController.resetGame());

// Example of how to handle keyboard input (to be implemented)
document.getElementById('keyboard').addEventListener('click', (event) => {
    const letter = event.target.innerText;
    if (letter) {
        gameController.guessLetter(letter);
    }
});

// Start the game on page load
window.onload = () => gameController.startGame();