// script.js

// Main Game Classes and Logic

// Data for story nodes
const storyData = {
    start: {
        text: "You are Frodo Baggins, living peacefully in the Shire. Your adventure begins when Gandalf visits and warns you about the Ring's danger. Do you accept the quest?",
        choices: [
            { text: "Accept the quest", next: "rivendell" },
            { text: "Refuse and stay in the Shire", next: "gameOver" }
        ]
    },
    rivendell: {
        text: "Gandalf takes you to Rivendell, where the Council of Elrond is held. The fate of the Ring is discussed. Do you agree to join the Fellowship?",
        choices: [
            { text: "Join the Fellowship", next: "fellowship" },
            { text: "Decline and leave Rivendell", next: "gameOver" }
        ]
    },
    fellowship: {
        text: "The Fellowship is formed, including Gandalf, Aragorn, Legolas, Gimli, Boromir, Sam, Merry, Pippin, and you. You set out on your journey. Soon, you face the Mines of Moria. Do you:",
        choices: [
            { text: "Enter Moria", next: "moria" },
            { text: "Avoid Moria and take a different route", next: "lothlorien" }
        ]
    },
    moria: {
        text: "In Moria, a Balrog appears! The Fellowship must decide: fight or flee?",
        choices: [
            { text: "Fight the Balrog", next: "balrogFight" },
            { text: "Flee back to Lothlórien", next: "lothlorien" }
        ]
    },
    balrogFight: {
        text: "You fight bravely, but the Balrog is too strong. The Fellowship is broken. You are separated. You find yourself alone. Do you:",
        choices: [
            { text: "Continue alone", next: "mountDoom" },
            { text: "Return to Rivendell", next: "gameOver" }
        ]
    },
    lothlorien: {
        text: "In Lothlórien, you rest and receive gifts. Frodo, with Sam, continues towards Mordor. You have a choice: keep the Ring or give it to Gandalf for safekeeping.",
        choices: [
            { text: "Keep the Ring", next: "mountDoom" },
            { text: "Give the Ring to Gandalf", next: "mountDoom" }
        ]
    },
    mountDoom: {
        text: "Frodo and Sam reach Mount Doom. The Ring is almost within reach. Do you:",
        choices: [
            { text: "Destroy the Ring", next: "victory" },
            { text: "Keep the Ring for yourself", next: "gameOver" }
        ]
    },
    victory: {
        text: "The Ring is destroyed! Middle-earth is saved. Congratulations, you have completed Frodo's journey!",
        choices: [
            { text: "Play Again", next: "start" }
        ]
    },
    gameOver: {
        text: "Your journey ends here. The fate of Middle-earth was not in your hands. Game Over.",
        choices: [
            { text: "Restart", next: "start" }
        ]
    }
};

// Character data
const characters = {
    Gandalf: {
        name: "Gandalf",
        dialogue: "Remember, Frodo, even the smallest person can change the course of the future."
    },
    Gollum: {
        name: "Gollum",
        dialogue: "My precious! Gollum Gollum!"
    }
};

// Items
const itemsData = {
    ring: { name: "The Ring", description: "A powerful and dangerous ring." },
    sting: { name: "Sting", description: "A sword given to Frodo." },
    lembas: { name: "Lembas Bread", description: "Elvish waybread for sustenance." }
};

// Classes
class Game {
    constructor() {
        this.storyManager = new StoryManager();
        this.uiController = new UIController();
        this.stateManager = new StateManager();
        this.inventory = new Inventory();
        this.characterInteraction = new CharacterInteraction();

        // Bind UI buttons
        document.getElementById('saveBtn').addEventListener('click', () => this.save());
        document.getElementById('loadBtn').addEventListener('click', () => this.load());
        document.getElementById('restartBtn').addEventListener('click', () => this.restart());
        document.getElementById('startBtn').addEventListener('click', () => this.startGame());
        document.getElementById('restartGameOver').addEventListener('click', () => this.restart());

        // Initialize game
        this.load(); // attempt to load saved game
        this.showStartScreen();
    }

    startGame() {
        this.stateManager.setState('playing');
        this.storyManager.loadNode('start');
        this.uiController.showGame();
        this.updateUI();
    }

    save() {
        const gameState = {
            currentNode: this.storyManager.currentNode,
            inventory: this.inventory.getItems(),
            gameState: this.stateManager.getState()
        };
        localStorage.setItem('lotr_frodo_save', JSON.stringify(gameState));
        alert('Game saved!');
    }

    load() {
        const saved = localStorage.getItem('lotr_frodo_save');
        if (saved) {
            try {
                const data = JSON.parse(saved);
                this.storyManager.loadNode(data.currentNode);
                this.inventory.setItems(data.inventory);
                this.stateManager.setState(data.gameState);
                this.uiController.showGame();
                this.updateUI();
            } catch (e) {
                console.error('Failed to load save:', e);
                this.showStartScreen();
            }
        } else {
            this.showStartScreen();
        }
    }

    restart() {
        localStorage.removeItem('lotr_frodo_save');
        this.storyManager.loadNode('start');
        this.inventory.clear();
        this.stateManager.setState('start');
        this.uiController.showGame();
        this.updateUI();
    }

    showStartScreen() {
        document.getElementById('game-start').classList.remove('hidden');
        document.getElementById('game-over').classList.add('hidden');
        this.uiController.hideGame();
    }

    showGameOver() {
        document.getElementById('game-over').classList.remove('hidden');
        document.getElementById('game-start').classList.add('hidden');
        this.uiController.hideGame();
    }

    updateUI() {
        const node = this.storyManager.currentNode;
        this.uiController.renderNarrative(storyData[node].text);
        this.uiController.renderChoices(storyData[node].choices);
        this.uiController.updateInventory(this.inventory.getItems());
        if (node === 'gameOver') {
            this.showGameOver();
        }
        if (node === 'victory') {
            // Show victory message
            this.showGameOver();
        }
    }
}

class StoryManager {
    constructor() {
        this.currentNode = 'start';
    }

    loadNode(nodeKey) {
        if (storyData[nodeKey]) {
            this.currentNode = nodeKey;
        } else {
            this.currentNode = 'start';
        }
    }

    advance(choiceNext) {
        this.loadNode(choiceNext);
    }
}

class UIController {
    constructor() {
        this.storyTextDiv = document.getElementById('story-text');
        this.choicesDiv = document.getElementById('choices');
        this.inventoryDiv = document.getElementById('inventory');
        this.gameContainer = document.getElementById('main-content');
        this.gameOverlay = document.getElementById('game-over');
        this.startOverlay = document.getElementById('game-start');
    }

    renderNarrative(text) {
        this.storyTextDiv.innerHTML = text;
    }

    renderChoices(choices) {
        this.choicesDiv.innerHTML = '';
        choices.forEach(choice => {
            const btn = document.createElement('button');
            btn.className = 'choice-button';
            btn.innerText = choice.text;
            btn.addEventListener('click', () => {
                game.storyManager.advance(choice.next);
                game.updateUI();
            });
            this.choicesDiv.appendChild(btn);
        });
    }

    updateInventory(items) {
        this.inventoryDiv.innerHTML = '';
        items.forEach(item => {
            const itemDiv = document.createElement('div');
            itemDiv.className = 'inventory-item';
            itemDiv.innerText = item.name;
            itemDiv.title = item.description;
            itemDiv.addEventListener('click', () => {
                // For simplicity, clicking uses the item
                alert(`You used ${item.name}.`);
                // Implement item effects if needed
            });
            this.inventoryDiv.appendChild(itemDiv);
        });
    }

    showGame() {
        this.gameContainer.style.display = 'flex';
        document.getElementById('game-over').classList.add('hidden');
        document.getElementById('game-start').classList.add('hidden');
    }

    hideGame() {
        this.gameContainer.style.display = 'none';
    }
}

class StateManager {
    constructor() {
        this.state = 'start'; // start, playing, paused, gameOver, completed
    }

    setState(state) {
        this.state = state;
    }

    getState() {
        return this.state;
    }
}

class Inventory {
    constructor() {
        this.items = [];
    }

    addItem(item) {
        this.items.push(item);
    }

    removeItem(itemName) {
        this.items = this.items.filter(i => i.name !== itemName);
    }

    hasItem(itemName) {
        return this.items.some(i => i.name === itemName);
    }

    getItems() {
        return this.items;
    }

    setItems(itemsArray) {
        this.items = itemsArray;
    }

    clear() {
        this.items = [];
    }
}

class CharacterInteraction {
    interact(characterKey) {
        const character = characters[characterKey];
        if (character) {
            alert(`${character.name}: "${character.dialogue}"`);
        }
    }

    triggerEvent(eventName) {
        // Placeholder for event triggers
        // For example, Gollum's dialogue or enemy encounters
    }
}

// Initialize game
const game = new Game();