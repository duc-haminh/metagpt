// script.js

// Core game components and logic

// Data for story nodes
const storyNodes = {
    "start": {
        id: "start",
        text: "You are a brave hobbit in the Shire, eager for adventure. Your journey begins at your cozy home. Do you venture into the woods or stay home?",
        choices: [
            { text: "Venture into the woods", nextNodeId: "woods" },
            { text: "Stay home", nextNodeId: "stayHome" }
        ],
        locationId: "shire"
    },
    "woods": {
        id: "woods",
        text: "The woods are dark and mysterious. You hear rustling leaves. Suddenly, a goblin appears! Do you fight or flee?",
        choices: [
            { text: "Fight", nextNodeId: "fightGoblin" },
            { text: "Flee", nextNodeId: "fleeWoods" }
        ],
        locationId: "mirkwood"
    },
    "stayHome": {
        id: "stayHome",
        text: "You decide to stay home, missing the adventure. But perhaps next time. The End.",
        choices: []
    },
    "fleeWoods": {
        id: "fleeWoods",
        text: "You run back to the Shire safely. Maybe adventure isn't for you today.",
        choices: []
    },
    "fightGoblin": {
        id: "fightGoblin",
        text: "You prepare to fight the goblin.",
        choices: [],
        enemyId: "goblin1"
    },
    "treasureRoom": {
        id: "treasureRoom",
        text: "You find a hidden treasure chest. Do you open it?",
        choices: [
            { text: "Open the chest", nextNodeId: "openChest" },
            { text: "Leave it", nextNodeId: "leaveChest" }
        ],
        locationId: "mirkwood"
    },
    "openChest": {
        id: "openChest",
        text: "The chest contains a magical sword! You add it to your inventory.",
        choices: [
            { text: "Continue your journey", nextNodeId: "end" }
        ],
        locationId: "mirkwood"
    },
    "leaveChest": {
        id: "leaveChest",
        text: "You leave the chest untouched and continue on your path.",
        choices: [
            { text: "Continue your journey", nextNodeId: "end" }
        ],
        locationId: "mirkwood"
    },
    "end": {
        id: "end",
        text: "Your adventure concludes for now. Well done!",
        choices: []
    }
};

// Data for enemies
const enemies = {
    "goblin1": {
        id: "goblin1",
        name: "Goblin",
        attributes: {
            health: 30,
            attack: 5,
            defense: 2
        },
        behavior: "aggressive"
    }
};

// Data for locations
const locations = {
    "shire": {
        id: "shire",
        name: "The Shire",
        description: "A peaceful land of hobbits, rolling hills, and cozy homes.",
        connectedLocations: ["mirkwood"]
    },
    "mirkwood": {
        id: "mirkwood",
        name: "Mirkwood Forest",
        description: "Dark, dense woods filled with mystery and danger.",
        connectedLocations: ["shire"]
    }
};

// Data for items
const items = {
    "sword": {
        id: "sword",
        name: "Magical Sword",
        type: "weapon",
        properties: {
            damage: 10
        }
    }
};

// Game State
let gameState = {
    currentNodeId: "start",
    player: {
        attributes: {
            health: 100,
            strength: 10,
            agility: 8,
            level: 1,
            experience: 0
        },
        inventory: [],
        locationId: "shire"
    },
    enemyStates: [],
    location: locations["shire"]
};

// Systems
const Narrative = {
    currentNode: null,
    getCurrentNode: function() {
        return storyNodes[gameState.currentNodeId];
    },
    setCurrentNode: function(nodeId) {
        gameState.currentNodeId = nodeId;
        this.currentNode = this.getCurrentNode();
    }
};

const Character = {
    getAttributes: function() {
        return gameState.player.attributes;
    },
    updateAttributes: function(updates) {
        Object.assign(gameState.player.attributes, updates);
        updateCharacterDisplay();
    }
};

const InventorySystem = {
    getItems: function() {
        return gameState.player.inventory;
    },
    addItem: function(item) {
        gameState.player.inventory.push(item);
        updateInventoryDisplay();
    },
    removeItem: function(itemId) {
        gameState.player.inventory = gameState.player.inventory.filter(i => i.id !== itemId);
        updateInventoryDisplay();
    }
};

const MapSystem = {
    getCurrentLocation: function() {
        return gameState.location;
    },
    navigateTo: function(locationId) {
        const loc = locations[locationId];
        if (loc) {
            gameState.location = loc;
            gameState.player.locationId = loc.id;
            updateLocationDisplay();
            // Update narrative with location info
            updateNarrative(`You arrive at ${loc.name}. ${loc.description}`);
        }
    }
};

const SaveSystem = {
    saveGame: function() {
        localStorage.setItem("lotr_save", JSON.stringify(gameState));
        alert("Game saved!");
    },
    loadGame: function() {
        const data = localStorage.getItem("lotr_save");
        if (data) {
            gameState = JSON.parse(data);
            // Update systems with loaded data
            MapSystem.navigateTo(gameState.location.id);
            Narrative.setCurrentNode(gameState.currentNodeId);
            updateInventoryDisplay();
            updateCharacterDisplay();
            updateLocationDisplay();
            updateNarrative("Game loaded. Continue your adventure.");
        } else {
            alert("No saved game found.");
        }
    }
};

const CombatSystem = {
    currentEnemy: null,
    startCombat: function(enemyId) {
        const enemyData = enemies[enemyId];
        if (enemyData) {
            this.currentEnemy = JSON.parse(JSON.stringify(enemyData)); // clone
            document.getElementById("combatSection").style.display = "block";
            document.getElementById("narrativeSection").style.display = "none";
            document.getElementById("choicesSection").innerHTML = "";
            document.getElementById("locationSection").style.display = "none";
            document.getElementById("inventorySection").style.display = "none";
            document.getElementById("combatSection").style.display = "block";
            updateCombatUI();
        }
    },
    attack: function() {
        if (this.currentEnemy) {
            const playerAttrs = Character.getAttributes();
            const damage = Math.max(0, playerAttrs.strength * 1 - this.currentEnemy.attributes.defense);
            this.currentEnemy.attributes.health -= damage;
            updateCombatUI();
            if (this.currentEnemy.attributes.health <= 0) {
                alert(`You defeated the ${this.currentEnemy.name}!`);
                this.endCombat(true);
            } else {
                this.enemyAttack();
            }
        }
    },
    enemyAttack: function() {
        const playerAttrs = Character.getAttributes();
        const damage = Math.max(0, this.currentEnemy.attributes.attack - playerAttrs.defense);
        playerAttrs.health -= damage;
        updateCharacterDisplay();
        if (playerAttrs.health <= 0) {
            alert("You have been defeated! Game over.");
            resetGame();
        }
    },
    endCombat: function(victory) {
        document.getElementById("combatSection").style.display = "none";
        document.getElementById("narrativeSection").style.display = "block";
        document.getElementById("locationSection").style.display = "block";
        document.getElementById("inventorySection").style.display = "block";
        this.currentEnemy = null;
        // After combat, proceed to next node if victory
        if (victory) {
            // For simplicity, move to 'end' node
            Narrative.setCurrentNode("end");
            updateNarrative(storyNodes["end"].text);
        }
    }
};

function updateCombatUI() {
    document.getElementById("playerHealth").innerText = `Player Health: ${gameState.player.attributes.health}`;
    document.getElementById("enemyHealth").innerText = `Enemy (${combatSystem.currentEnemy.name}) Health: ${combatSystem.currentEnemy.attributes.health}`;
}

// UI update functions
function updateNarrative(text) {
    document.getElementById("narrativeText").value = text;
}

function updateChoices(choices) {
    const choicesDiv = document.getElementById("choicesSection");
    choicesDiv.innerHTML = "";
    choices.forEach((choice, index) => {
        const btn = document.createElement("button");
        btn.innerText = choice.text;
        btn.onclick = () => {
            makeChoice(choice.nextNodeId);
        };
        choicesDiv.appendChild(btn);
    });
}

function updateLocationDisplay() {
    const loc = MapSystem.getCurrentLocation();
    document.getElementById("locationDescription").innerText = loc.description;
}

function updateInventoryDisplay() {
    const invList = document.getElementById("inventoryDisplay");
    invList.innerHTML = "";
    gameState.player.inventory.forEach(item => {
        const li = document.createElement("li");
        li.innerText = item.name;
        invList.appendChild(li);
    });
}

function updateCharacterDisplay() {
    // For simplicity, no separate display, but can be extended
}

// Game control functions
function startGame() {
    Narrative.setCurrentNode("start");
    loadCurrentNode();
}

function loadCurrentNode() {
    const node = Narrative.getCurrentNode();
    updateNarrative(node.text);
    updateChoices(node.choices);
    // Update location if specified
    if (node.locationId) {
        MapSystem.navigateTo(node.locationId);
    }
    // Check for enemy
    if (node.enemyId) {
        CombatSystem.startCombat(node.enemyId);
    }
}

function makeChoice(nextNodeId) {
    Narrative.setCurrentNode(nextNodeId);
    loadCurrentNode();
}

function navigateTo(locationId) {
    MapSystem.navigateTo(locationId);
    // After navigation, load the node at that location if any
    // For simplicity, assume location nodes are part of story
    // For now, just update narrative with location info
    updateNarrative(`You are now at ${locations[locationId].name}. ${locations[locationId].description}`);
    updateChoices([]);
}

function addItem(itemId) {
    const item = items[itemId];
    if (item) {
        InventorySystem.addItem(item);
    }
}

function removeItem(itemId) {
    InventorySystem.removeItem(itemId);
}

function startCombat(enemyId) {
    CombatSystem.startCombat(enemyId);
}

function endCombat() {
    CombatSystem.endCombat(true);
}

function saveGame() {
    SaveSystem.saveGame();
}

function loadGame() {
    SaveSystem.loadGame();
}

// Event listeners
document.getElementById("attackButton").onclick = () => {
    CombatSystem.attack();
};
document.getElementById("fleeButton").onclick = () => {
    CombatSystem.endCombat(false);
};
document.getElementById("saveButton").onclick = () => {
    saveGame();
};
document.getElementById("loadButton").onclick = () => {
    loadGame();
};
document.getElementById("moveButton").onclick = () => {
    // For simplicity, move to connected location
    const currentLoc = MapSystem.getCurrentLocation();
    const connected = currentLoc.connectedLocations;
    if (connected.length > 0) {
        navigateTo(connected[0]);
    }
};

// Initialize game
startGame();