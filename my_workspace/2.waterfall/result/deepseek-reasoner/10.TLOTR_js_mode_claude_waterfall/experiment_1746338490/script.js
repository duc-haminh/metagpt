// script.js
class GameEngine {
    static currentState = 'START';
    static storyFlags = {
        fellowship: ['Frodo', 'Sam', 'Merry', 'Pippin', 'Gandalf', 'Aragorn', 'Legolas', 'Gimli', 'Boromir'],
        locations: {},
        corruption: 0
    };

    static init() {
        this.inventorySystem = new InventorySystem();
        this.storyManager = new StoryManager();
        this.uiManager = new UIManager();
        this.saveSystem = new SaveSystem();
        
        document.addEventListener('choiceSelected', (e) => this.handleChoice(e.detail));
        window.addEventListener('resize', () => this.uiManager.handleResize());
        
        this.startNewGame();
    }

    static startNewGame() {
        this.currentState = 'PLAY';
        this.storyFlags = { fellowship: [...this.storyFlags.fellowship], locations: {}, corruption: 0 };
        this.inventorySystem.reset();
        this.storyManager.loadStory();
        this.uiManager.showScene(this.storyManager.getCurrentScene());
    }

    static handleChoice(choiceId) {
        const nextScene = this.storyManager.resolveChoice(choiceId, this.inventorySystem);
        this.uiManager.showScene(nextScene);
        this.saveSystem.autoSave();
    }

    static saveGame() {
        this.saveSystem.saveToLocal();
    }

    static loadGame() {
        this.saveSystem.loadFromLocal();
    }

    static toggleMenu() {
        document.getElementById('menu-overlay').style.display = 
            document.getElementById('menu-overlay').style.display === 'flex' ? 'none' : 'flex';
    }
}

class StoryManager {
    constructor() {
        this.storyData = {};
    }

    loadStory() {
        this.storyData = {
            scenes: {
                'shire_start': {
                    text: "The air is sweet with pipe-weed. At Bilbo's birthday party, he suddenly disappears. Do you:",
                    choices: [
                        { id: 'take_ring', text: "Take the Ring", next: 'shire_ring', itemRequired: null },
                        { id: 'refuse_ring', text: "Refuse the Ring", next: 'shire_refuse' }
                    ]
                },
                'moria_entrance': {
                    text: "Before the Walls of Moria. The Watcher in the Water! Do you:",
                    choices: [
                        { id: 'enter_moria', text: "Enter Moria", next: 'moria_inside' },
                        { id: 'avoid_moria', text: "Go around", next: 'caradhras' }
                    ]
                }
            }
        };
    }

    getCurrentScene() {
        return this.storyData.scenes['shire_start']; // Simplified for example
    }

    resolveChoice(choiceId, inventory) {
        const scene = this.getCurrentScene();
        const choice = scene.choices.find(c => c.id === choiceId);
        
        if (choice.itemRequired && !inventory.hasItem(choice.itemRequired)) {
            return { ...scene, text: "You lack the required item!" };
        }
        
        GameEngine.storyFlags.corruption += choice.corruption || 0;
        return this.storyData.scenes[choice.next];
    }
}

class UIManager {
    static showScene(scene) {
        const textEl = document.getElementById('main-text');
        textEl.innerHTML = scene.text;
        
        const choicesEl = document.getElementById('choices');
        choicesEl.innerHTML = scene.choices.map((c, i) => `
            <button class="choice-btn" data-choice="${c.id}">
                ${i+1}. ${c.text}
            </button>
        `).join('');
        
        document.querySelectorAll('.choice-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.dispatchEvent(new CustomEvent('choiceSelected', {
                    detail: btn.dataset.choice
                }));
            });
        });
    }

    static toggleInventory() {
        const invPanel = document.querySelector('.inventory-panel');
        invPanel.classList.toggle('collapsed');
    }
}

class InventorySystem {
    constructor() {
        this.items = new Set();
    }

    addItem(itemId) {
        this.items.add(itemId);
        this.updateUI();
    }

    hasItem(itemId) {
        return this.items.has(itemId);
    }

    updateUI() {
        document.getElementById('item-count').textContent = this.items.size;
        document.getElementById('inventory-items').innerHTML = 
            Array.from(this.items).map(item => `<div class="item">${item}</div>`).join('');
    }

    reset() {
        this.items.clear();
        this.updateUI();
    }
}

class SaveSystem {
    saveToLocal() {
        const saveData = {
            version: '1.0',
            timestamp: new Date().toISOString(),
            sceneId: 'current_scene',
            inventory: Array.from(GameEngine.inventorySystem.items),
            flags: GameEngine.storyFlags
        };
        localStorage.setItem('lotr_save', JSON.stringify(saveData));
    }

    loadFromLocal() {
        const saveData = JSON.parse(localStorage.getItem('lotr_save'));
        if (this.validateSave(saveData)) {
            GameEngine.inventorySystem.items = new Set(saveData.inventory);
            GameEngine.storyFlags = saveData.flags;
            // Additional loading logic
        }
    }

    validateSave(save) {
        return save && save.version === '1.0' && save.inventory;
    }

    autoSave() {
        this.saveToLocal();
    }
}

// Initialize the game
window.onload = () => GameEngine.init();