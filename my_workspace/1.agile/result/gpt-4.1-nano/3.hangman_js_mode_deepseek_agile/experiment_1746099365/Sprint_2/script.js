// script.js

// WordSelector component
const WordSelector = {
    wordBank: [
        "apple", "banana", "orange", "grape", "watermelon",
        "strawberry", "kiwi", "pineapple", "mango", "blueberry",
        "pear", "peach", "cherry", "lemon", "lime",
        "coconut", "apricot", "plum", "pomegranate", "melon",
        "kiwi", "papaya", "guava", "fig", "date",
        "nectarine", "apricot", "blackberry", "raspberry", "cranberry",
        "passionfruit", "lychee", "dragonfruit", "passionfruit", "cantaloupe",
        "honeydew", "persimmon", "kumquat", "starfruit", "tangerine",
        "clementine", "mandarin", "grapefruit", "pomegranate", "olive",
        "avocado", "tomato", "cucumber", "lettuce", "carrot",
        "broccoli", "cauliflower", "pepper", "onion", "garlic"
    ],
    selectRandomWord() {
        const index = Math.floor(Math.random() * this.wordBank.length);
        return this.wordBank[index];
    }
};

// GameEngine component
const GameEngine = {
    currentWord: "",
    guessedLetters: new Set(),
    remainingAttempts: 6,
    score: 0,
    gameState: "playing", // "playing", "won", "lost"

    initializeGame() {
        this.currentWord = WordSelector.selectRandomWord();
        this.guessedLetters.clear();
        this.remainingAttempts = 6;
        this.gameState = "playing";
        UI.renderWordDisplay(this.getWordProgress());
        UI.renderGuessedLetters(this.guessedLetters);
        UI.renderAttempts(this.remainingAttempts);
        UI.renderScore(this.score);
        UI.updateKeyboard();
    },

    processGuess(letter) {
        if (this.gameState !== "playing") return;
        if (this.guessedLetters.has(letter)) return;

        this.guessedLetters.add(letter);
        if (this.currentWord.includes(letter)) {
            // Correct guess
            this.score += 10; // optional scoring
        } else {
            // Incorrect guess
            this.remainingAttempts -= 1;
        }

        // Check for win
        if (this.checkWin()) {
            this.gameState = "won";
            this.score += 50; // bonus for winning
            alert("Congratulations! You won!");
        } else if (this.checkLoss()) {
            this.gameState = "lost";
            alert(`Game Over! The word was: ${this.currentWord}`);
        }

        // Update UI
        UI.renderWordDisplay(this.getWordProgress());
        UI.renderGuessedLetters(this.guessedLetters);
        UI.renderAttempts(this.remainingAttempts);
        UI.renderScore(this.score);
        UI.updateKeyboard();
    },

    checkWin() {
        for (let char of this.currentWord) {
            if (!this.guessedLetters.has(char)) {
                return false;
            }
        }
        return true;
    },

    checkLoss() {
        return this.remainingAttempts <= 0;
    },

    getWordProgress() {
        let display = "";
        for (let char of this.currentWord) {
            if (this.guessedLetters.has(char)) {
                display += char + " ";
            } else {
                display += "_ ";
            }
        }
        return display.trim();
    },

    resetGame() {
        this.initializeGame();
    }
};

// UserInterface component
const UI = {
    wordDisplay: document.getElementById("word-display"),
    guessedLettersDiv: document.getElementById("guessed-letters"),
    attemptsDiv: document.getElementById("attempts"),
    scoreDiv: document.getElementById("score"),
    keyboardDiv: document.getElementById("keyboard"),
    resetButton: document.getElementById("reset-button"),

    renderWordDisplay(wordProgress) {
        this.wordDisplay.textContent = wordProgress;
    },

    renderGuessedLetters(letters) {
        this.guessedLettersDiv.textContent = "Guessed Letters: " + Array.from(letters).join(", ");
    },

    renderAttempts(remainingAttempts) {
        this.attemptsDiv.textContent = "Remaining Attempts: " + remainingAttempts;
    },

    renderScore(score) {
        this.scoreDiv.textContent = "Score: " + score;
    },

    updateKeyboard() {
        const alphabet = "abcdefghijklmnopqrstuvwxyz".split("");
        this.keyboardDiv.innerHTML = "";
        alphabet.forEach(letter => {
            const button = document.createElement("div");
            button.textContent = letter;
            button.className = "key";

            if (GameEngine.guessedLetters.has(letter)) {
                if (GameEngine.currentWord.includes(letter)) {
                    button.classList.add("correct");
                } else {
                    button.classList.add("incorrect");
                }
                button.style.pointerEvents = "none"; // disable after guessed
            }

            button.addEventListener("click", () => {
                GameEngine.processGuess(letter);
            });
            this.keyboardDiv.appendChild(button);
        });
    },

    bindUserInput(callback) {
        this.resetButton.addEventListener("click", () => {
            callback();
        });
    },

    updateUI() {
        this.renderWordDisplay(GameEngine.getWordProgress());
        this.renderGuessedLetters(GameEngine.guessedLetters);
        this.renderAttempts(GameEngine.remainingAttempts);
        this.renderScore(GameEngine.score);
        this.updateKeyboard();
    }
};

// Initialize game
window.onload = () => {
    GameEngine.initializeGame();
    UI.bindUserInput(() => {
        GameEngine.resetGame();
    });
};