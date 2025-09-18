// script.js
class GameState {
    constructor() {
        this.currentLocation = 'shire';
        this.inventory = [];
        this.companions = [];
    }
}

const game = new GameState();
const gameData = {
    locations: {
        shire: {
            title: "The Shire",
            description: "You stand at Bag End, smoke curling from nearby chimneys. The smell of second breakfast fills the air.",
            choices: [
                { text: "Go to Rivendell", target: "rivendell", itemRequired: null },
                { text: "Visit the Green Dragon Inn", target: "inn", itemRequired: null }
            ],
            dialogue: "Gandalf says: 'All we have to decide is what to do with the time that is given us.'"
        },
        rivendell: {
            title: "Rivendell",
            description: "The Last Homely House shines in the valley. Elven songs echo between the waterfalls.",
            choices: [
                { text: "Enter the Council of Elrond", target: "council", itemRequired: "ring" },
                { text: "Return to the Shire", target: "shire", itemRequired: null }
            ],
            dialogue: "Elrond greets you: 'The ring cannot be hidden forever. The hour grows late.'"
        }
    }
};

function initializeGame() {
    updateDisplay();
}

function updateDisplay() {
    const location = gameData.locations[game.currentLocation];
    
    // Update location info
    document.getElementById('location-title').textContent = location.title;
    document.getElementById('location-description').textContent = location.description;
    
    // Update character dialogue
    document.getElementById('character-speech').textContent = location.dialogue;
    
    // Update choices
    const choicesContainer = document.getElementById('choices');
    choicesContainer.innerHTML = '';
    location.choices.forEach(choice => {
        const button = document.createElement('button');
        button.textContent = choice.text;
        if (choice.itemRequired && !game.inventory.includes(choice.itemRequired)) {
            button.disabled = true;
        }
        button.addEventListener('click', () => makeChoice(choice.target));
        choicesContainer.appendChild(button);
    });
    
    // Update inventory
    const inventoryList = document.getElementById('inventory-items');
    inventoryList.innerHTML = game.inventory.map(item => `<li>${item}</li>`).join('');
}

function makeChoice(targetLocation) {
    game.currentLocation = targetLocation;
    updateDisplay();
}

// Initialize game when loaded
document.addEventListener('DOMContentLoaded', initializeGame);