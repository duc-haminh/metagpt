# lotr_adventure.py

import json
import os
import sys
import threading
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from colorama import init, Fore, Style

init(autoreset=True)

# Data Structures

@dataclass
class Item:
    name: str
    description: str
    effects: Dict[str, object] = field(default_factory=dict)
    type: str = "misc"

@dataclass
class DialogueOption:
    text: str
    nextDialogue: Optional['Dialogue'] = None
    effect: Optional[Dict[str, object]] = None

@dataclass
class Dialogue:
    text: str
    responses: List[DialogueOption]

@dataclass
class Character:
    name: str
    role: str  # Player or NPC
    stats: Dict[str, int]
    inventory: List[Item] = field(default_factory=list)
    dialogueOptions: List[Dialogue] = field(default_factory=list)

@dataclass
class Location:
    name: str
    description: str
    exits: Dict[str, str]
    objects: List[object] = field(default_factory=list)

@dataclass
class GameState:
    playerLocation: str
    playerStats: Dict[str, int]
    inventory: List[Item]
    flags: Dict[str, bool]
    ringCorruptionLevel: int
    fellowshipMembers: List[Character]

# Component Implementations

class UIRenderer:
    def __init__(self):
        self.display = {
            "locationDescription": "",
            "dialogueText": "",
            "combatStatus": "",
            "inventoryList": "",
            "gameOverMessage": ""
        }

    def displayText(self, text):
        print(Fore.CYAN + text)

    def displayChoices(self, choices):
        for idx, choice in enumerate(choices, 1):
            print(f"{idx}. {choice}")

    def updateDisplay(self):
        # For simplicity, just print the latest info
        pass

    def showLocation(self, description):
        print(Fore.GREEN + description)

    def showDialogue(self, text):
        print(Fore.YELLOW + text)

    def showInventory(self, items):
        if not items:
            print(Fore.MAGENTA + "Your inventory is empty.")
        else:
            print(Fore.MAGENTA + "Your inventory:")
            for item in items:
                print(f" - {item.name}: {item.description}")

    def showGameOver(self, message):
        print(Fore.RED + message)

class LocationManager:
    def __init__(self, locations: Dict[str, Location], start_location: str):
        self.locations = locations
        self.currentLocation = self.locations[start_location]

    def moveTo(self, destination):
        if destination in self.currentLocation.exits.values():
            for loc_name, loc in self.locations.items():
                if loc.name == destination:
                    self.currentLocation = loc
                    return True
        return False

    def getLocationDescription(self):
        return self.currentLocation.description

    def getAvailableExits(self):
        return self.currentLocation.exits

class CharacterSystem:
    def __init__(self, characters: List[Character]):
        self.characters = characters

    def interact(self, character_name):
        for c in self.characters:
            if c.name.lower() == character_name.lower():
                return c
        return None

    def manageStats(self, character: Character, action: str):
        # Placeholder for managing stats
        pass

    def getCharacterInfo(self):
        return self.characters

class InventorySystem:
    def __init__(self):
        self.items: List[Item] = []

    def addItem(self, item: Item):
        self.items.append(item)

    def removeItem(self, item: Item):
        if item in self.items:
            self.items.remove(item)

    def listItems(self):
        return self.items

    def hasItem(self, itemName):
        return any(item.name.lower() == itemName.lower() for item in self.items)

class CombatEngine:
    def __init__(self):
        pass

    def startCombat(self, player: Character, enemy: Character):
        print(Fore.RED + f"Combat started between {player.name} and {enemy.name}!")
        turn_order = [player, enemy]
        while True:
            for attacker in turn_order:
                defender = turn_order[1] if attacker == turn_order[0] else turn_order[0]
                damage = self.calculateDamage(attacker, defender)
                defender.stats['health'] -= damage
                print(Fore.RED + f"{attacker.name} attacks {defender.name} for {damage} damage!")
                if defender.stats['health'] <= 0:
                    print(Fore.GREEN + f"{defender.name} has been defeated!")
                    return attacker == player  # True if player wins
                time.sleep(1)

    def attack(self, attacker: Character, defender: Character):
        damage = self.calculateDamage(attacker, defender)
        defender.stats['health'] -= damage
        return damage

    def defend(self, character: Character):
        # Placeholder for defend logic
        pass

    def calculateDamage(self, attacker: Character, defender: Character):
        base_damage = attacker.stats.get('strength', 1)
        # Could add weapon effects here
        return max(1, base_damage + int(0.1 * base_damage))

    def checkEndConditions(self):
        # Placeholder
        pass

class DialogueSystem:
    def __init__(self):
        pass

    def startDialogue(self, character: Character):
        # For simplicity, pick the first dialogue option
        if character.dialogueOptions:
            dialogue = character.dialogueOptions[0]
            print(Fore.YELLOW + dialogue.text)
            # For now, auto-select first response
            if dialogue.responses:
                response = dialogue.responses[0]
                print(Fore.CYAN + response.text)
                # Apply effects if any
                return response.effect
        return None

    def chooseResponse(self, responseOption):
        # Placeholder
        pass

    def getDialogueText(self):
        # Placeholder
        pass

class SaveLoadManager:
    def __init__(self, filename='savegame.json'):
        self.filename = filename

    def saveGame(self, gameState: GameState):
        try:
            with open(self.filename, 'w') as f:
                json.dump(gameState.__dict__, f, default=str)
            print(Fore.GREEN + "Game saved successfully.")
        except Exception as e:
            print(Fore.RED + f"Error saving game: {e}")

    def loadGame(self):
        if not os.path.exists(self.filename):
            print(Fore.RED + "No saved game found.")
            return None
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
            # Reconstruct GameState
            game_state = GameState(
                playerLocation=data['playerLocation'],
                playerStats=data['playerStats'],
                inventory=[Item(**item) for item in data['inventory']],
                flags=data['flags'],
                ringCorruptionLevel=data['ringCorruptionLevel'],
                fellowshipMembers=[]  # For simplicity, ignore restoring NPCs
            )
            print(Fore.GREEN + "Game loaded successfully.")
            return game_state
        except Exception as e:
            print(Fore.RED + f"Error loading game: {e}")
            return None

class RingMechanics:
    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.corruptionLevel = game_state.ringCorruptionLevel

    def applyCorruption(self):
        # Increase corruption over time or with certain actions
        self.corruptionLevel += 1
        self.checkCorruptionLevel()

    def checkCorruptionLevel(self):
        level = self.corruptionLevel
        if level < 5:
            print(Fore.MAGENTA + "The Ring's influence is growing subtly.")
        elif level < 10:
            print(Fore.MAGENTA + "The Ring's corruption is strong. Morality wanes.")
        else:
            print(Fore.RED + "The Ring's corruption has overwhelmed you! You feel loss of control.")
            # Possible story branching or game over
            # For simplicity, end game
            print(Fore.RED + "You have succumbed to the Ring's power. Game Over.")
            sys.exit()

    def affectGameplay(self):
        # For example, reduce morality, influence combat, etc.
        pass

class FellowshipManager:
    def __init__(self):
        self.members: List[Character] = []

    def manageMembers(self):
        # Placeholder
        pass

    def manageResources(self):
        # Placeholder
        pass

class GameEngine:
    def __init__(self):
        self.ui = UIRenderer()
        self.locations = {}
        self.characters = []
        self.player = None
        self.locationManager = None
        self.characterSystem = None
        self.inventorySystem = InventorySystem()
        self.combatEngine = CombatEngine()
        self.dialogueSystem = DialogueSystem()
        self.saveLoadManager = SaveLoadManager()
        self.fellowshipManager = FellowshipManager()
        self.ringMechanics = None
        self.gameState = None
        self.isRunning = True

    def load(self):
        # Initialize game data
        self.createLocations()
        self.createCharacters()
        self.createPlayer()
        self.locationManager = LocationManager(self.locations, 'Shire')
        self.characterSystem = CharacterSystem(self.characters)
        self.gameState = GameState(
            playerLocation=self.locationManager.currentLocation.name,
            playerStats=self.player.stats,
            inventory=self.player.inventory,
            flags={},
            ringCorruptionLevel=0,
            fellowshipMembers=self.characters
        )
        self.ringMechanics = RingMechanics(self.gameState)

    def createLocations(self):
        # Sample locations
        self.locations = {
            'Shire': Location(
                name='Shire',
                description='A peaceful land of hobbits, rolling hills and cozy homes.',
                exits={'north': 'Bree', 'east': 'Rivendell'}
            ),
            'Bree': Location(
                name='Bree',
                description='A bustling town at the crossroads of Middle-earth.',
                exits={'south': 'Shire'}
            ),
            'Rivendell': Location(
                name='Rivendell',
                description='Elven refuge nestled in the mountains.',
                exits={'west': 'Shire'}
            )
        }

    def createCharacters(self):
        # Sample characters
        gandalf = Character(
            name='Gandalf',
            role='NPC',
            stats={'health': 100, 'strength': 10, 'intelligence': 20, 'corruption': 0},
            dialogueOptions=[
                Dialogue(
                    text='Greetings, traveler. Will you join the quest?',
                    responses=[
                        DialogueOption(text='Yes, I will join.', effect={'join': 'fellowship'}),
                        DialogueOption(text='No, I must decline.', effect={'decline': True})
                    ]
                )
            ]
        )
        aragorn = Character(
            name='Aragorn',
            role='NPC',
            stats={'health': 120, 'strength': 15, 'intelligence': 12, 'corruption': 0}
        )
        self.characters = [gandalf, aragorn]

    def createPlayer(self):
        # For simplicity, create a default player
        self.player = Character(
            name='Frodo',
            role='Player',
            stats={'health': 80, 'strength': 5, 'intelligence': 10, 'corruption': 0},
            inventory=[]
        )
        # Add the One Ring
        ring = Item(
            name='One Ring',
            description='The One Ring of Power.',
            effects={'corruption': 2},
            type='ring'
        )
        self.player.inventory.append(ring)
        self.inventorySystem.addItem(ring)

    def start(self):
        self.load()
        self.mainLoop()

    def mainLoop(self):
        while self.isRunning:
            self.ui.showLocation(self.locationManager.getLocationDescription())
            self.ui.displayText("What would you like to do?")
            command = input("> ").strip().lower()
            self.handleInput(command)

    def handleInput(self, command):
        if command in ['quit', 'exit']:
            self.ui.showGameOver("Thanks for playing!")
            self.isRunning = False
            return
        elif command.startswith('go '):
            direction = command[3:]
            self.move(direction)
        elif command.startswith('talk to '):
            name = command[8:]
            self.talkTo(name)
        elif command == 'look':
            self.ui.showLocation(self.locationManager.getLocationDescription())
        elif command == 'inventory':
            self.ui.showInventory(self.inventorySystem.listItems())
        elif command.startswith('use '):
            item_name = command[4:]
            self.useItem(item_name)
        elif command.startswith('attack '):
            enemy_name = command[7:]
            self.attackEnemy(enemy_name)
        elif command == 'save':
            self.saveLoadManager.saveGame(self.gameState)
        elif command == 'load':
            loaded_state = self.saveLoadManager.loadGame()
            if loaded_state:
                self.restoreGameState(loaded_state)
        else:
            self.ui.displayText("Unknown command.")

    def move(self, direction):
        exits = self.locationManager.getAvailableExits()
        if direction in exits:
            destination_name = exits[direction]
            success = self.locationManager.moveTo(destination_name)
            if success:
                self.gameState.playerLocation = self.locationManager.currentLocation.name
                self.ringMechanics.applyCorruption()
            else:
                self.ui.displayText("You can't go that way.")
        else:
            self.ui.displayText("No exit in that direction.")

    def talkTo(self, name):
        character = self.characterSystem.interact(name)
        if character:
            effect = self.dialogueSystem.startDialogue(character)
            if effect:
                self.processDialogueEffect(effect)
        else:
            self.ui.displayText("No such character here.")

    def processDialogueEffect(self, effect):
        if not effect:
            return
        if 'join' in effect:
            # Add to fellowship
            self.fellowshipManager.members.append(self.player)
            self.ui.displayText("You have joined the fellowship!")
        elif 'decline' in effect:
            self.ui.displayText("You declined to join the quest.")

    def useItem(self, item_name):
        if self.inventorySystem.hasItem(item_name):
            item = next((i for i in self.inventorySystem.listItems() if i.name.lower() == item_name.lower()), None)
            if item:
                if item.name == 'One Ring':
                    self.ui.displayText("You put on the One Ring. Its power is tempting.")
                    self.gameState.ringCorruptionLevel += item.effects.get('corruption', 0)
                    self.ringMechanics.applyCorruption()
                else:
                    self.ui.displayText(f"You used {item.name}.")
        else:
            self.ui.displayText("You don't have that item.")

    def attackEnemy(self, enemy_name):
        enemy = self.characterSystem.interact(enemy_name)
        if enemy:
            success = self.combatEngine.startCombat(self.player, enemy)
            if success:
                self.ui.displayText("You won the combat!")
            else:
                self.ui.displayText("You were defeated. Game Over.")
                self.isRunning = False
        else:
            self.ui.displayText("No such enemy here.")

    def saveGame(self):
        self.saveLoadManager.saveGame(self.gameState)

    def restoreGameState(self, state: GameState):
        self.gameState = state
        # Reconstruct current location
        loc_name = state.playerLocation
        if loc_name in self.locations:
            self.locationManager = LocationManager(self.locations, loc_name)
        # Reconstruct player
        self.player = Character(
            name='Frodo',
            role='Player',
            stats=state.playerStats,
            inventory=state.inventory
        )
        self.ringMechanics = RingMechanics(self.gameState)

# Main execution
if __name__ == "__main__":
    game = GameEngine()
    game.start()