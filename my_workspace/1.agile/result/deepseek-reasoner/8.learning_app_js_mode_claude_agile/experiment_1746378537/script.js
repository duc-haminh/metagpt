// script.js
class ContentManager {
    constructor() {
        this.vocabularyDecks = {
            basic: [
                {
                    word: "Hello",
                    definition: "Used as a greeting",
                    example: "Hello! How are you?",
                    image: "",
                    nextReview: Date.now(),
                    interval: 1
                },
                {
                    word: "Goodbye",
                    definition: "Used when parting",
                    example: "Goodbye! See you tomorrow!",
                    image: "",
                    nextReview: Date.now(),
                    interval: 1
                }
            ]
        };
    }

    getDeck(deckName) {
        return this.vocabularyDecks[deckName] || [];
    }
}

class UserManager {
    constructor() {
        this.userProgress = JSON.parse(localStorage.getItem('vocabularyProgress')) || {
            knownWords: [],
            deckProgress: {},
            lastActive: Date.now()
        };
    }

    saveProgress() {
        localStorage.setItem('vocabularyProgress', JSON.stringify(this.userProgress));
    }

    updateCardProgress(card, performance) {
        const cardProgress = this.userProgress.deckProgress[card.word] || card;
        const newInterval = performance === 'know' ? cardProgress.interval * 2 : 1;
        
        cardProgress.interval = newInterval;
        cardProgress.nextReview = Date.now() + newInterval * 86400000;
        this.userProgress.deckProgress[card.word] = cardProgress;
        this.saveProgress();
    }
}

class VocabularyModule {
    constructor() {
        this.contentManager = new ContentManager();
        this.userManager = new UserManager();
        this.currentDeck = [];
        this.currentCardIndex = 0;
        
        this.initDOMReferences();
        this.initEventListeners();
        this.loadDeck('basic');
    }

    initDOMReferences() {
        this.flashcardElement = document.querySelector('.flashcard');
        this.wordElement = document.querySelector('.word');
        this.definitionElement = document.querySelector('.definition');
        this.exampleElement = document.querySelector('.example');
        this.progressElement = document.querySelector('.circular-progress');
        this.progressText = document.querySelector('.progress-text');
    }

    initEventListeners() {
        this.flashcardElement.addEventListener('click', () => this.toggleCard());
        document.getElementById('know-btn').addEventListener('click', () => this.handleResponse('know'));
        document.getElementById('unsure-btn').addEventListener('click', () => this.handleResponse('unsure'));
        document.getElementById('next-btn').addEventListener('click', () => this.nextCard());
    }

    loadDeck(deckName) {
        this.currentDeck = this.contentManager.getDeck(deckName);
        this.currentCardIndex = 0;
        this.updateProgressDisplay();
        this.showCurrentCard();
    }

    toggleCard() {
        this.flashcardElement.classList.toggle('flipped');
    }

    showCurrentCard() {
        const card = this.currentDeck[this.currentCardIndex];
        this.wordElement.textContent = card.word;
        this.definitionElement.textContent = card.definition;
        this.exampleElement.textContent = card.example;
        this.flashcardElement.classList.remove('flipped');
    }

    handleResponse(response) {
        const currentCard = this.currentDeck[this.currentCardIndex];
        this.userManager.updateCardProgress(currentCard, response);
        this.updateProgressDisplay();
    }

    nextCard() {
        this.currentCardIndex = (this.currentCardIndex + 1) % this.currentDeck.length;
        this.showCurrentCard();
    }

    updateProgressDisplay() {
        const progress = Object.keys(this.userManager.userProgress.deckProgress).length;
        const total = this.currentDeck.length;
        const percentage = Math.round((progress / total) * 100);
        
        this.progressElement.style.background = 
            `conic-gradient(${var(--secondary-color)} ${percentage}%, #ddd ${percentage}% 100%)`;
        this.progressText.textContent = `${percentage}% Complete`;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new VocabularyModule();
});