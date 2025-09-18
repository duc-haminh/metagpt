// script.js
class GameManager {
    constructor() {
        this.gameState = {
            mode: 'exploration',
            currentLocation: 'shire',
            visitedLocations: []
        };
        
        this.playerState = {
            health: 100,
            maxHealth: 100,
            inventory: [],
            activeQuests: [],
            completedQuests: []
        };
        
        this.uiElements = {
            mainView: document.getElementById('main-view'),
            dialogBox: document.getElementById('dialog-box'),
            dialogText: document.getElementById('dialog-text'),
            dialogChoices: document.getElementById('dialog-choices'),
            healthValue: document.getElementById('health-value'),
            questIndicator: document.getElementById('current-quest'),
            inventoryItems: document.getElementById('inventory-items'),
            activeQuests: document.getElementById('active-quests'),
            sidebar: document.getElementById('sidebar')
        };
        
        this.initEventListeners();
        this.updateUI();
    }
    
    initEventListeners() {
        document.getElementById('sidebar-toggle').addEventListener('click', () => {
            this.uiElements.sidebar.classList.toggle('collapsed');
        });
        
        document.getElementById('explore-btn').addEventListener('click', () => {
            this.startExploration();
        });
        
        document.getElementById('inventory-btn').addEventListener('click', () => {
            this.toggleInventory();
        });
    }
    
    updateUI() {
        this.uiElements.healthValue.textContent = this.playerState.health;
        
        // Update health bar color based on health percentage
        const healthPercent = (this.playerState.health / this.playerState.maxHealth) * 100;
        this.uiElements.healthValue.style.color = healthPercent > 60 ? '#33ff33' : 
                                                 healthPercent > 30 ? '#ffcc00' : '#ff3333';
    }
    
    startExploration() {
        this.gameState.mode = 'exploration';
        this.showMessage("You begin exploring the area...");
    }
    
    toggleInventory() {
        this.uiElements.sidebar.classList.toggle('collapsed');
    }
    
    showMessage(text, choices = []) {
        this.uiElements.dialogText.textContent = text;
        this.uiElements.dialogChoices.innerHTML = '';
        
        if (choices.length > 0) {
            choices.forEach(choice => {
                const button = document.createElement('button');
                button.textContent = choice.text;
                button.className = 'choice-btn';
                button.addEventListener('click', choice.action);
                this.uiElements.dialogChoices.appendChild(button);
            });
        }
    }
}

// Initialize the game when the page loads
window.addEventListener('DOMContentLoaded', () => {
    const game = new GameManager();
    
    // Initial game message
    game.showMessage(
        "In the land of Middle-earth, where shadows grow long, your journey begins. " +
        "The Shire lies peaceful before you, but dark tidings whisper on the wind. " +
        "What path will you choose, traveler?",
        [
            {
                text: "Explore the Shire",
                action: () => game.startExploration()
            },
            {
                text: "Check your belongings",
                action: () => game.toggleInventory()
            }
        ]
    );
});