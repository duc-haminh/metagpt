# lotr_adventure.py

import json
import os
import sys
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from colorama import init, Fore, Style

init(autoreset=True)

# Data Classes for core structures

@dataclass
class Item:
    id: str
    name: str
    description: str
    type: str
    effects: Dict

@dataclass
class Character:
    id: str
    name: str
    attributes: Dict
    status: Dict

@dataclass
class Location:
    id: str
    name: str
    description: str
    exits: Dict[str, str]
    items: List[Item] = field(default_factory=list)
    npcs: List[Character] = field(default_factory=list)

@dataclass
class DialogueNode:
    id: str
    text: str
    choices: List[Dict]  # Each choice: {'id': str, 'text': str, 'nextNodeId': str}

@dataclass
class GameState:
    player: Character
    currentLocation: Location
    fellowship: List[Character]
    inventory: List[Item]
    ringCorruption: int
    gameProgress: Dict
    saveTimestamp: str

# Component Implementations

class LocationManager:
    def __init__(self):
        self.locations: Dict[str, Location] = {}
        self.currentLocation: Optional[Location] = None

    def loadLocations(self):
        # For simplicity, define locations inline
        # In a full implementation, load from files or data structures
        # Example locations
        self.locations = {
            "Shire": Location(
                id="Shire",
                name="The Shire",
                description="A peaceful land of hobbits, rolling hills and cozy hobbit-holes.",
                exits={"north": "Bree"},
                items=[],
                npcs=[]
            ),
            "Bree": Location(
                id="Bree",
                name="Bree",
                description="A bustling town at the crossroads of Middle-earth.",
                exits={"south": "Shire", "east": "Rivendell"},
                items=[],
                npcs=[]
            ),
            "Rivendell": Location(
                id="Rivendell",
                name="Rivendell",
                description="Elven refuge nestled in the mountains, home of wisdom and peace.",
                exits={"west": "Bree"},
                items=[],
                npcs=[]
            )
        }

    def getCurrentLocation(self):
        return self.currentLocation

    def navigate(self, direction):
        if direction in self.currentLocation.exits:
            loc_id = self.currentLocation.exits[direction]
            self.currentLocation = self.locations.get(loc_id)
            return True
        else:
            return False

class CharacterSystem:
    def __init__(self):
        self.characters: Dict[str, Character] = {}
        self.fellowship: List[Character] = []

    def createCharacter(self, id, name, traits):
        char = Character(id=id, name=name, attributes={"health": 100, "morale": 100, "traits": traits}, status={})
        self.characters[id] = char
        return char

    def manageFellowship(self):
        # For simplicity, fellowship is managed via add/remove
        pass

    def interactWithCharacter(self, characterId):
        # Placeholder for dialogue or interaction
        pass

    def updateCharacterStatus(self, characterId, statusChanges):
        if characterId in self.characters:
            for key, value in statusChanges.items():
                if key in self.characters[characterId].attributes:
                    self.characters[characterId].attributes[key] += value

class InventorySystem:
    def __init__(self):
        self.inventory: List[Item] = []

    def addItem(self, item):
        self.inventory.append(item)

    def removeItem(self, itemId):
        self.inventory = [item for item in self.inventory if item.id != itemId]

    def useItem(self, itemId):
        item = self.examineItem(itemId)
        if item:
            # Implement effects based on item type
            return item
        return None

    def examineItem(self, itemId):
        for item in self.inventory:
            if item.id == itemId:
                return item
        return None

class CombatEngine:
    def __init__(self):
        self.combatants: List[Character] = []
        self.currentTurn: Optional[Character] = None
        self.combatLog: List[str] = []

    def initiateCombat(self, enemy: Character, player: Character):
        self.combatants = [player, enemy]
        self.currentTurn = player
        self.combatLog = []
        self.combatLoop()

    def executeTurn(self, attacker: Character, defender: Character, attackType: str):
        damage = self.calculateDamage(attacker, defender, attackType)
        defender.attributes["health"] -= damage
        self.combatLog.append(f"{attacker.name} attacks {defender.name} for {damage} damage.")
        if defender.attributes["health"] <= 0:
            defender.attributes["health"] = 0
            self.combatLog.append(f"{defender.name} has been defeated.")

    def calculateDamage(self, attacker: Character, defender: Character, attackType: str):
        base_damage = 10
        # Could add more complex logic based on traits, attackType
        return base_damage

    def resolveOutcome(self):
        # Check if player or enemy defeated
        pass

    def combatLoop(self):
        # Simplified combat loop
        pass

class DialogueSystem:
    def __init__(self):
        self.currentDialogue: Optional[DialogueNode] = None
        self.playerChoices: List[Dict] = []

    def startDialogue(self, npcId):
        # For simplicity, define a static dialogue
        node = DialogueNode(
            id="start",
            text="Greetings, traveler. What brings you to Rivendell?",
            choices=[
                {"id": "1", "text": "I'm seeking wisdom.", "nextNodeId": "wisdom"},
                {"id": "2", "text": "Just passing through.", "nextNodeId": "passage"}
            ]
        )
        self.currentDialogue = node
        return node

    def presentChoices(self):
        if self.currentDialogue:
            print(Fore.CYAN + self.currentDialogue.text)
            for choice in self.currentDialogue.choices:
                print(f"{choice['id']}. {choice['text']}")

    def processResponse(self, choiceId):
        for choice in self.currentDialogue.choices:
            if choice['id'] == choiceId:
                next_node_id = choice['nextNodeId']
                # For simplicity, only two nodes
                if next_node_id == "wisdom":
                    return DialogueNode(
                        id="wisdom",
                        text="The road ahead is perilous. Be prepared.",
                        choices=[]
                    )
                elif next_node_id == "passage":
                    return DialogueNode(
                        id="passage",
                        text="Safe travels, friend.",
                        choices=[]
                    )
        return None

class RingMechanics:
    def __init__(self):
        self.corruptionLevel = 0
        self.thresholds = [25, 50, 75, 100]

    def applyCorruption(self, amount):
        self.corruptionLevel += amount
        if self.corruptionLevel > 100:
            self.corruptionLevel = 100

    def checkCorruptionLevel(self):
        return self.corruptionLevel

    def affectGameplay(self, game_state):
        # For example, if corruption is high, reduce player's morale
        if self.corruptionLevel >= 50:
            game_state.player.attributes["morale"] -= 10
            print(Fore.RED + "The Ring's corruption weighs heavily on your mind.")

class SaveLoadManager:
    def __init__(self, filepath='savegame.json'):
        self.saveFilePath = filepath

    def saveGame(self, game_state: GameState):
        data = {
            "player": {
                "id": game_state.player.id,
                "name": game_state.player.name,
                "attributes": game_state.player.attributes,
                "status": game_state.player.status
            },
            "currentLocation": game_state.currentLocation.id,
            "fellowship": [
                {
                    "id": c.id,
                    "name": c.name,
                    "attributes": c.attributes,
                    "status": c.status
                } for c in game_state.fellowship
            ],
            "inventory": [
                {
                    "id": item.id,
                    "name": item.name,
                    "description": item.description,
                    "type": item.type,
                    "effects": item.effects
                } for item in game_state.inventory
            ],
            "ringCorruption": game_state.ringCorruption,
            "gameProgress": game_state.gameProgress,
            "saveTimestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        with open(self.saveFilePath, 'w') as f:
            json.dump(data, f, indent=4)
        print(Fore.GREEN + "Game saved successfully.")

    def loadGame(self):
        if not os.path.exists(self.saveFilePath):
            print(Fore.RED + "No save file found.")
            return None
        with open(self.saveFilePath, 'r') as f:
            data = json.load(f)
        # Reconstruct game state
        # For simplicity, only partial reconstruction
        # In full implementation, reconstruct objects properly
        return data

class UIRenderer:
    def renderLocationDescription(self, location: Location):
        print(Fore.YELLOW + f"\nYou are at {location.name}")
        print(location.description)
        if location.items:
            print("Items here:")
            for item in location.items:
                print(f"- {item.name}")
        if location.npcs:
            print("People here:")
            for npc in location.npcs:
                print(f"- {npc.name}")
        print("Exits:")
        for direction in location.exits:
            print(f"- {direction}")

    def displayPrompt(self):
        print(Fore.MAGENTA + "\nWhat would you like to do?")

    def showDialogue(self, dialogue: DialogueNode):
        print(Fore.CYAN + dialogue.text)
        for choice in dialogue.choices:
            print(f"{choice['id']}. {choice['text']}")

    def displayInventory(self, inventory: List[Item]):
        print(Fore.GREEN + "\nYour Inventory:")
        for idx, item in enumerate(inventory, 1):
            print(f"{idx}. {item.name} - {item.description}")

    def showStatus(self, player: Character):
        print(Fore.WHITE + "\nPlayer Status:")
        for attr, value in player.attributes.items():
            print(f"{attr.capitalize()}: {value}")

    def displayMessages(self, messages: List[str]):
        for msg in messages:
            print(msg)

# Main Game Engine

class GameEngine:
    def __init__(self):
        self.locationManager = LocationManager()
        self.characterSystem = CharacterSystem()
        self.inventorySystem = InventorySystem()
        self.combatEngine = CombatEngine()
        self.dialogueSystem = DialogueSystem()
        self.ringMechanics = RingMechanics()
        self.saveLoadManager = SaveLoadManager()
        self.uiRenderer = UIRenderer()
        self.gameState: Optional[GameState] = None
        self.gameRunning = True

    def start(self):
        # Load locations
        self.locationManager.loadLocations()
        # Create player character
        self.createPlayer()
        # Set starting location
        self.locationManager.currentLocation = self.locationManager.locations["Shire"]
        # Initialize game state
        self.gameState = GameState(
            player=self.characterSystem.characters["player"],
            currentLocation=self.locationManager.getCurrentLocation(),
            fellowship=[],
            inventory=self.inventorySystem.inventory,
            ringCorruption=0,
            gameProgress={},
            saveTimestamp=""
        )
        self.mainLoop()

    def createPlayer(self):
        # For simplicity, create a hobbit
        traits = ["brave", "curious"]
        player_char = self.characterSystem.createCharacter("player", "Frodo Baggins", traits)
        # Add the Ring to inventory
        ring = Item(id="ring", name="One Ring", description="The One Ring of Power.", type="ring", effects={})
        self.inventorySystem.addItem(ring)

    def mainLoop(self):
        while self.gameRunning:
            # Render location
            loc = self.locationManager.getCurrentLocation()
            self.uiRenderer.renderLocationDescription(loc)
            # Show status
            self.uiRenderer.showStatus(self.gameState.player)
            # Check ring corruption effects
            self.ringMechanics.affectGameplay(self.gameState)
            # Present options
            self.uiRenderer.displayPrompt()
            # Get user input
            user_input = input("> ").strip().lower()
            self.processInput(user_input)

    def processInput(self, user_input):
        # Basic command parsing
        if user_input in ["quit", "exit"]:
            self.gameRunning = False
            print(Fore.RED + "Thanks for playing!")
            self.saveLoadManager.saveGame(self.gameState)
            sys.exit()
        elif user_input.startswith("go "):
            direction = user_input[3:]
            success = self.locationManager.navigate(direction)
            if success:
                self.gameState.currentLocation = self.locationManager.getCurrentLocation()
            else:
                print(Fore.RED + "You can't go that way.")
        elif user_input == "look":
            loc = self.locationManager.getCurrentLocation()
            self.uiRenderer.renderLocationDescription(loc)
        elif user_input == "inventory":
            self.uiRenderer.displayInventory(self.gameState.inventory)
        elif user_input.startswith("take "):
            item_name = user_input[5:]
            self.takeItem(item_name)
        elif user_input.startswith("use "):
            item_name = user_input[4:]
            self.useItem(item_name)
        elif user_input == "talk":
            self.talkToNPC()
        elif user_input == "save":
            self.saveLoadManager.saveGame(self.gameState)
        elif user_input == "load":
            data = self.saveLoadManager.loadGame()
            if data:
                self.restoreGameState(data)
        elif user_input == "fight":
            self.initiateCombat()
        else:
            print(Fore.RED + "Unknown command.")

    def takeItem(self, item_name):
        loc = self.locationManager.getCurrentLocation()
        for item in loc.items:
            if item.name.lower() == item_name:
                self.gameState.inventory.append(item)
                loc.items.remove(item)
                print(Fore.GREEN + f"You took {item.name}.")
                return
        print(Fore.RED + "Item not found here.")

    def useItem(self, item_name):
        for item in self.gameState.inventory:
            if item.name.lower() == item_name:
                # Implement specific effects
                if item.id == "ring":
                    self.ringMechanics.applyCorruption(10)
                    print(Fore.MAGENTA + "You feel the Ring's power weighing on you.")
                else:
                    print(Fore.YELLOW + f"You used {item.name}.")
                return
        print(Fore.RED + "Item not in inventory.")

    def talkToNPC(self):
        loc = self.locationManager.getCurrentLocation()
        if not loc.npcs:
            print(Fore.RED + "No one to talk to here.")
            return
        npc = loc.npcs[0]  # For simplicity, pick first
        dialogue_node = self.dialogueSystem.startDialogue(npc.id)
        self.dialogueSystem.presentChoices()
        choice = input("> ").strip()
        next_node = self.dialogueSystem.processResponse(choice)
        if next_node:
            self.dialogueSystem.currentDialogue = next_node
            self.uiRenderer.showDialogue(next_node)
        else:
            print(Fore.RED + "Dialogue ended.")

    def initiateCombat(self):
        # For simplicity, create an enemy
        enemy = Character(id="orc1", name="Orc Warrior", attributes={"health": 50, "morale": 50, "traits": []}, status={})
        self.combatEngine.initiateCombat(enemy, self.gameState.player)
        # After combat, check outcome
        if self.gameState.player.attributes["health"] <= 0:
            print(Fore.RED + "You have been defeated. Game over.")
            self.gameRunning = False
        elif enemy.attributes["health"] <= 0:
            print(Fore.GREEN + "You defeated the enemy!")

    def saveGame(self):
        self.saveLoadManager.saveGame(self.gameState)

    def restoreGameState(self, data):
        # For simplicity, only partial restore
        # In full implementation, reconstruct objects
        print(Fore.YELLOW + "Game loaded. (Functionality to fully restore not implemented in this stub.)")

# Entry point
if __name__ == "__main__":
    game = GameEngine()
    game.start()