// script.js
class Game {
    constructor() {
        this.player = new Player();
        this.locations = this.createLocations();
        this.currentState = 'start';
        this.currentLocation = this.locations['The Shire'];
        this.init();
    }

    init() {
        this.updateUI();
    }

    createLocations() {
        return {
            'The Shire': new Location("You are in The Shire, a peaceful place.", ["Go to Bree"]),
            'Bree': new Location("You are in Bree, a bustling village.", ["Go to Rivendell", "Talk to Gandalf"]),
            'Rivendell': new Location("You are in Rivendell, the Last Homely House.", ["Form the Fellowship"]),
            'Moria': new Location("You are in the dark mines of Moria.", ["Cross the Bridge", "Fight Orcs"]),
            'Lothlórien': new Location("You are in the beautiful woods of Lothlórien.", ["Rest", "Talk to Galadriel"]),
            'Isengard': new Location("You are in Isengard, home of Saruman.", ["Confront Saruman"]),
            'Helm\'s Deep': new Location("You are at Helm's Deep, preparing for battle.", ["Fight the Uruk-hai"]),
            'Mount Doom': new Location("You are at Mount Doom, the fate of the Ring awaits.", ["Destroy the Ring"])
        };
    }

    makeChoice(choice) {
        switch (this.currentLocation.description) {
            case "You are in The Shire, a peaceful place.":
                if (choice === "Go to Bree") {
                    this.currentLocation = this.locations['Bree'];
                }
                break;
            case "You are in Bree, a bustling village.":
                if (choice === "Go to Rivendell") {
                    this.currentLocation = this.locations['Rivendell'];
                } else if (choice === "Talk to Gandalf") {
                    alert("Gandalf: A wizard is never late, Frodo Baggins.");
                }
                break;
            case "You are in Rivendell, the Last Homely House.":
                if (choice === "Form the Fellowship") {
                    this.currentLocation = this.locations['Moria'];
                }
                break;
            case "You are in the dark mines of Moria.":
                if (choice === "Cross the Bridge") {
                    this.currentLocation = this.locations['Lothlórien'];
                } else if (choice === "Fight Orcs") {
                    alert("You fought bravely but were overwhelmed. Game Over.");
                    this.currentState = 'game_over';
                }
                break;
            case "You are in the beautiful woods of Lothlórien.":
                if (choice === "Rest") {
                    alert("You rest and regain your strength.");
                } else if (choice === "Talk to Galadriel") {
                    alert("Galadriel: Even the smallest person can change the course of the future.");
                }
                break;
            case "You are in Isengard, home of Saruman.":
                if (choice === "Confront Saruman") {
                    alert("You confronted Saruman and escaped with your life.");
                    this.currentLocation = this.locations['Helm\'s Deep'];
                }
                break;
            case "You are at Helm's Deep, preparing for battle.":
                if (choice === "Fight the Uruk-hai") {
                    alert("You fought valiantly and survived.");
                    this.currentLocation = this.locations['Mount Doom'];
                }
                break;
            case "You are at Mount Doom, the fate of the Ring awaits.":
                if (choice === "Destroy the Ring") {
                    alert("You have destroyed the Ring! The quest is complete.");
                    this.currentState = 'game_over';
                }
                break;
        }
        this.updateUI();
    }

    updateUI() {
        document.getElementById('main-area').innerText = this.currentLocation.description;
        const choicesArea = document.getElementById('choices-area');
        choicesArea.innerHTML = '';
        this.currentLocation.choices.forEach(choice => {
            const button = document.createElement('button');
            button.innerText = choice;
            button.className = 'choice-button';
            button.onclick = () => this.makeChoice(choice);
            choicesArea.appendChild(button);
        });
        this.updateInventory();
        this.updateStatus();
    }

    updateInventory() {
        const inventoryArea = document.getElementById('inventory-area');
        inventoryArea.innerText = "Inventory: " + this.player.inventory.items.join(', ');
    }

    updateStatus() {
        const statusArea = document.getElementById('status-area');
        statusArea.innerText = "Current State: " + this.currentState;
    }
}

class Player {
    constructor() {
        this.inventory = new Inventory();
        this.currentLocation = null;
    }
}

class Location {
    constructor(description, choices) {
        this.description = description;
        this.choices = choices;
    }
}

class Inventory {
    constructor() {
        this.items = [];
    }

    addItem(item) {
        this.items.push(item);
    }

    removeItem(item) {
        this.items = this.items.filter(i => i !== item);
    }
}

window.onload = () => {
    new Game();
};