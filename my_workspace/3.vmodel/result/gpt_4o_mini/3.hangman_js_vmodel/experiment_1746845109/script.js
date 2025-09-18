// script.js
class WordSelection {
    constructor() {
        this.wordList = ["javascript", "hangman", "programming", "development", "interface"];
        this.selectedWord = "";
    }

    getWord() {
        const randomIndex = Math.floor(Math.random() * this.wordList.length);
        this.selectedWord = this.wordList[randomIndex];
        return this.selectedWord;
    }

    setWordList(words) {
        this.wordList = words;
    }
}

class GameLogicController {
    constructor() {
        this.currentWord = "";
        this.correctGuesses = new Set();
        this.incorrectGuesses = new Set();
        this.maxIncorrectGuesses = 6;
        this.currentState = "initial";
    }

    startGame(wordSelection) {
        this.currentWord = wordSelection.getWord();
        this.correctGuesses.clear();
        this.incorrectGuesses.clear();
        this.currentState = "in_progress";
        this.updateDisplay();
    }

    guessLetter(letter) {
        if (this.currentState !== "in_progress") return;

        if (this.currentWord.includes(letter)) {
            this.correctGuesses.add(letter);
        } else {
            this.incorrectGuesses.add(letter);
        }

        this.checkWinCondition();
        this.checkLoseCondition();
        this.updateDisplay();
    }

    checkWinCondition() {
        if ([...this.currentWord].every(letter => this.correctGuesses.has(letter))) {
            this.currentState = "won";
            this.updateDisplay();
        }
    }

    checkLoseCondition() {
        if (this.incorrectGuesses.size > this.maxIncorrectGuesses) {
            this.currentState = "lost";
            this.updateDisplay();
        }
    }

    resetGame(wordSelection) {
        this.startGame(wordSelection);
    }

    updateDisplay() {
        const wordDisplay = document.getElementById("wordDisplay");
        const correctGuessesDisplay = document.getElementById("correctGuesses");
        const incorrectGuessesDisplay = document.getElementById("incorrectGuesses");
        const messageDisplay = document.getElementById("message");
        const hangmanDisplay = document.getElementById("hangman");

        wordDisplay.innerHTML = this.currentWord.split('').map(letter => this.correctGuesses.has(letter) ? letter : '_').join(' ');
        correctGuessesDisplay.innerHTML = `Correct Guesses: ${[...this.correctGuesses].join(', ')}`;
        incorrectGuessesDisplay.innerHTML = `Incorrect Guesses: ${[...this.incorrectGuesses].join(', ')}`;
        hangmanDisplay.innerHTML = this.renderHangman();

        if (this.currentState === "won") {
            messageDisplay.innerHTML = "Congratulations! You've won!";
        } else if (this.currentState === "lost") {
            messageDisplay.innerHTML = `Game Over! The word was "${this.currentWord}".`;
        } else {
            messageDisplay.innerHTML = "";
        }
    }

    renderHangman() {
        const stages = [
            "😶", // 0
            "😟", // 1
            "😦", // 2
            "😧", // 3
            "😨", // 4
            "😱", // 5
            "💀"  // 6
        ];
        return stages[this.incorrectGuesses.size];
    }
}

class ScoreManager {
    constructor() {
        this.score = 0;
    }

    incrementScore() {
        this.score += 10;
    }

    getScore() {
        return this.score;
    }
}

class DifficultyManager {
    constructor() {
        this.currentDifficulty = "easy";
    }

    setDifficulty(level) {
        this.currentDifficulty = level;
    }

    getDifficulty() {
        return this.currentDifficulty;
    }
}

const wordSelection = new WordSelection();
const gameLogic = new GameLogicController();
const scoreManager = new ScoreManager();
const difficultyManager = new DifficultyManager();

document.getElementById("submitGuess").addEventListener("click", () => {
    const letterInput = document.getElementById("letterInput");
    const letter = letterInput.value.toLowerCase();
    letterInput.value = '';
    if (letter && letter.length === 1) {
        gameLogic.guessLetter(letter);
    }
});

document.getElementById("resetGame").addEventListener("click", () => {
    gameLogic.resetGame(wordSelection);
    scoreManager.incrementScore();
    document.getElementById("scoreDisplay").innerHTML = `Score: ${scoreManager.getScore()}`;
});

document.getElementById("difficultySelect").addEventListener("change", (event) => {
    difficultyManager.setDifficulty(event.target.value);
    gameLogic.resetGame(wordSelection);
});

gameLogic.startGame(wordSelection);