# lotr_adventure.py

import json
import os
import pickle
import random
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
from colorama import init, Fore, Style

init(autoreset=True)

# Data Models

class ItemType(Enum):
    WEAPON = "weapon"
    POTION = "potion"
    RING = "ring"
    MISC = "misc"

@dataclass
class Effect:
    name: str
    modifier: callable  # Function to modify stats
    duration: Optional[int] = None  # None for indefinite

@dataclass
class Item:
    name: str
    type: ItemType
    effects: List[Effect]
    description: str

@dataclass
class Stats:
    health: int
    strength: int
    intelligence: int
    willpower: int
    shadow: int

@dataclass
class Character:
    name: str
    stats: Stats
    experience: int
    level: int
    statusEffects: List[str] = field(default_factory=list)

@dataclass
class Location:
    name: str
    description: str
    connections: Dict[str, 'Location'] = field(default_factory=dict)
    npcs: List['NPC'] = field(default_factory=list)
    items: List[Item] = field(default_factory=list)

@dataclass
class Enemy:
    name: str
    stats: Stats
    abilities: List[str]
    loot: List[Item]

@dataclass
class GameState:
    currentLocation: Location
    playerCharacter: Character
    inventory: List[Item]
    storyFlags: Dict[str, bool]
    fellowship: List[Character]
    ringCorruptionLevel: int
    currentModuleStates: Dict[str, object] = field(default_factory=dict)

# NPC class for dialogues
@dataclass
class NPC:
    name: str
    dialogue: Dict[str, str]  # key: response, value: reply
    # For simplicity, dialogues are key-value pairs

# Module Implementations

class LocationManager:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def getDescription(self):
        loc = self.game_state.currentLocation
        desc = f"{Fore.GREEN}{loc.name}\n{Style.RESET_ALL}{loc.description}\n"
        if loc.items:
            desc += "Items here: " + ", ".join([item.name for item in loc.items]) + "\n"
        if loc.npcs:
            desc += "People here: " + ", ".join([npc.name for npc in loc.npcs]) + "\n"
        desc += "Exits: " + ", ".join(loc.connections.keys())
        return desc

    def getOptions(self):
        return list(self.game_state.currentLocation.connections.keys())

    def move(self, direction: str):
        current_loc = self.game_state.currentLocation
        if direction in current_loc.connections:
            self.game_state.currentLocation = current_loc.connections[direction]
            return True
        else:
            return False

class CharacterSystem:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def createCharacter(self, name: str, race: str):
        # Basic stats based on race
        if race == "Hobbit":
            stats = Stats(health=100, strength=10, intelligence=12, willpower=14, shadow=0)
        elif race == "Human":
            stats = Stats(health=110, strength=12, intelligence=12, willpower=12, shadow=0)
        elif race == "Elf":
            stats = Stats(health=90, strength=8, intelligence=16, willpower=14, shadow=0)
        elif race == "Dwarf":
            stats = Stats(health=120, strength=14, intelligence=10, willpower=12, shadow=0)
        else:
            stats = Stats(health=100, strength=10, intelligence=10, willpower=10, shadow=0)
        character = Character(name=name, stats=stats, experience=0, level=1)
        self.game_state.playerCharacter = character
        return character

    def updateStats(self, character: Character, effects: List[Effect]):
        for effect in effects:
            effect.modifier(character.stats)

    def levelUp(self, character: Character):
        # Simple level-up logic
        if character.experience >= 100 * character.level:
            character.level += 1
            character.stats.health += 10
            character.stats.strength += 2
            character.stats.intelligence += 2
            character.stats.willpower += 2
            print(Fore.YELLOW + f"{character.name} has leveled up to level {character.level}!")

class InventorySystem:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def addItem(self, item: Item):
        self.game_state.inventory.append(item)

    def removeItem(self, item_name: str):
        self.game_state.inventory = [item for item in self.game_state.inventory if item.name != item_name]

    def useItem(self, item_name: str):
        for item in self.game_state.inventory:
            if item.name == item_name:
                # Apply effects
                for effect in item.effects:
                    effect.modifier(self.game_state.playerCharacter.stats)
                self.removeItem(item_name)
                print(Fore.CYAN + f"Used {item_name}.")
                return True
        print(Fore.RED + f"Item {item_name} not found.")
        return False

    def listInventory(self):
        if not self.game_state.inventory:
            return "Your inventory is empty."
        return "Inventory: " + ", ".join([item.name for item in self.game_state.inventory])

class CombatSystem:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def startBattle(self, enemy: Enemy):
        print(Fore.RED + f"A wild {enemy.name} appears!")
        while True:
            # Player turn
            print(f"Your health: {self.game_state.playerCharacter.stats.health}")
            print(f"{enemy.name} health: {enemy.stats.health}")
            action = input("Choose action (attack, defend, use item): ").lower()
            if action == "attack":
                damage = max(0, self.game_state.playerCharacter.stats.strength + random.randint(-2, 2))
                enemy.stats.health -= damage
                print(Fore.YELLOW + f"You dealt {damage} damage to {enemy.name}.")
            elif action == "defend":
                print("You brace for the next attack.")
                # Could implement defense mechanics
            elif action == "use item":
                # For simplicity, list inventory and select
                print(self.game_state.inventory)
                item_name = input("Enter item name to use: ")
                InventorySystem(self.game_state).useItem(item_name)
            else:
                print("Invalid action.")
                continue

            if enemy.stats.health <= 0:
                print(Fore.GREEN + f"You defeated {enemy.name}!")
                # Loot
                for item in enemy.loot:
                    InventorySystem(self.game_state).addItem(item)
                    print(Fore.CYAN + f"Found {item.name}!")
                return True

            # Enemy turn
            damage = max(0, enemy.stats.strength + random.randint(-2, 2))
            self.game_state.playerCharacter.stats.health -= damage
            print(Fore.RED + f"{enemy.name} dealt {damage} damage to you.")

            if self.game_state.playerCharacter.stats.health <= 0:
                print(Fore.RED + "You have been defeated...")
                return False

class DialogueSystem:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def startDialogue(self, npc: NPC):
        print(Fore.MAGENTA + f"You are talking to {npc.name}.")
        for key, reply in npc.dialogue.items():
            print(f"{key}")
        response = input("Your response: ")
        reply = npc.dialogue.get(response, "They do not understand.")
        print(f"{npc.name}: {reply}")
        # Update story flags or states based on response if needed
        # For simplicity, assume no flags

class PuzzleSystem:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def presentPuzzle(self):
        # Simple riddle
        print("Solve this riddle: What has roots as nobody sees, is taller than trees, up, up it goes, but never grows?")
        answer = input("Your answer: ").lower()
        if "mountain" in answer:
            print(Fore.GREEN + "Correct! You may proceed.")
            self.game_state.storyFlags["puzzle_solved"] = True
            return True
        else:
            print(Fore.RED + "Incorrect. Try again later.")
            return False

class SaveLoadManager:
    def __init__(self, filename='savegame.pkl'):
        self.filename = filename

    def saveGame(self, game_state: GameState):
        with open(self.filename, 'wb') as f:
            pickle.dump(game_state, f)
        print(Fore.CYAN + "Game saved.")

    def loadGame(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'rb') as f:
                game_state = pickle.load(f)
            print(Fore.CYAN + "Game loaded.")
            return game_state
        else:
            print(Fore.RED + "No saved game found.")
            return None

class RingMechanics:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def applyCorruption(self, usage: bool):
        if usage:
            self.game_state.ringCorruptionLevel += 5
            if self.game_state.ringCorruptionLevel > 100:
                self.game_state.ringCorruptionLevel = 100
            self.modifyCharacterEffects()

    def modifyCharacterEffects(self):
        level = self.game_state.ringCorruptionLevel
        # For simplicity, reduce willpower and increase shadow
        self.game_state.playerCharacter.stats.willpower = max(0, 14 - level // 10)
        self.game_state.playerCharacter.stats.shadow = level
        print(Fore.MAGENTA + f"Ring corruption level: {level}")

    def checkThreshold(self):
        if self.game_state.ringCorruptionLevel >= 100:
            print(Fore.RED + "The Ring's corruption has overwhelmed you!")
            # Trigger bad ending or game over
            return True
        return False

class FellowshipManager:
    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def addMember(self, character: Character):
        self.game_state.fellowship.append(character)
        print(Fore.CYAN + f"{character.name} has joined your fellowship.")

    def removeMember(self, character_name: str):
        self.game_state.fellowship = [c for c in self.game_state.fellowship if c.name != character_name]
        print(Fore.CYAN + f"{character_name} has left your fellowship.")

# Main Game Engine

class GameEngine:
    def __init__(self):
        self.game_state = None
        self.location_manager = None
        self.character_system = None
        self.inventory_system = None
        self.combat_system = None
        self.dialogue_system = None
        self.puzzle_system = None
        self.save_load_manager = SaveLoadManager()
        self.ring_mechanics = None
        self.fellowship_manager = None

    def initialize_game(self):
        # Load or start new game
        loaded_state = self.save_load_manager.loadGame()
        if loaded_state:
            self.game_state = loaded_state
        else:
            self.setup_new_game()
        # Initialize modules
        self.location_manager = LocationManager(self.game_state)
        self.character_system = CharacterSystem(self.game_state)
        self.inventory_system = InventorySystem(self.game_state)
        self.combat_system = CombatSystem(self.game_state)
        self.dialogue_system = DialogueSystem(self.game_state)
        self.puzzle_system = PuzzleSystem(self.game_state)
        self.ring_mechanics = RingMechanics(self.game_state)
        self.fellowship_manager = FellowshipManager(self.game_state)

    def setup_new_game(self):
        # Create starting location
        shire = Location(
            name="The Shire",
            description="A peaceful land of hobbits, rolling hills and cozy hobbit-holes."
        )
        Rivendell = Location(
            name="Rivendell",
            description="Elven refuge, a haven of wisdom and beauty."
        )
        Moria = Location(
            name="Moria",
            description="An ancient underground city, dark and dangerous."
        )
        # Connect locations
        shire.connections = {"north": Rivendell}
        Rivendell.connections = {"south": shire, "east": Moria}
        Moria.connections = {"west": Rivendell}

        # Create player character
        self.character_system = CharacterSystem(None)
        player_name = input("Enter your name: ")
        print("Choose your race: (Hobbit, Human, Elf, Dwarf)")
        race = input().title()
        self.character_system.createCharacter(player_name, race)

        # Initialize game state
        self.game_state = GameState(
            currentLocation=shire,
            playerCharacter=self.game_state.playerCharacter,
            inventory=[],
            storyFlags={},
            fellowship=[],
            ringCorruptionLevel=0,
            currentModuleStates={}
        )

        # Add starting items
        ring = Item(
            name="One Ring",
            type=ItemType.RING,
            effects=[],
            description="The One Ring of Power."
        )
        self.game_state.inventory.append(ring)

    def main_loop(self):
        self.initialize_game()
        print(Fore.YELLOW + "Welcome to the Lord of the Rings Text Adventure!")
        while True:
            print("\n" + self.location_manager.getDescription())
            command = input("\nWhat do you want to do? ").lower()
            self.handle_command(command)

    def handle_command(self, command: str):
        if command in ["north", "south", "east", "west"]:
            moved = self.location_manager.move(command)
            if not moved:
                print(Fore.RED + "You can't go that way.")
        elif command == "look":
            print(self.location_manager.getDescription())
        elif command == "inventory":
            print(self.inventory_system.listInventory())
        elif command.startswith("talk"):
            # For simplicity, talk to first NPC
            loc = self.game_state.currentLocation
            if loc.npcs:
                npc = loc.npcs[0]
                self.dialogue_system.startDialogue(npc)
            else:
                print("No one to talk to here.")
        elif command.startswith("move"):
            parts = command.split()
            if len(parts) > 1:
                direction = parts[1]
                moved = self.location_manager.move(direction)
                if not moved:
                    print(Fore.RED + "Cannot move in that direction.")
            else:
                print("Specify direction to move.")
        elif command == "use ring":
            # Use ring and apply corruption
            ring = next((item for item in self.game_state.inventory if item.name == "One Ring"), None)
            if ring:
                self.ring_mechanics.applyCorruption(True)
                print("You feel a strange power emanating from the Ring.")
            else:
                print("You don't have the Ring.")
        elif command == "save":
            self.save_load_manager.saveGame(self.game_state)
        elif command == "load":
            loaded_state = self.save_load_manager.loadGame()
            if loaded_state:
                self.game_state = loaded_state
                # Reinitialize modules with new game_state
                self.location_manager = LocationManager(self.game_state)
                self.character_system = CharacterSystem(self.game_state)
                self.inventory_system = InventorySystem(self.game_state)
                self.combat_system = CombatSystem(self.game_state)
                self.dialogue_system = DialogueSystem(self.game_state)
                self.puzzle_system = PuzzleSystem(self.game_state)
                self.ring_mechanics = RingMechanics(self.game_state)
                self.fellowship_manager = FellowshipManager(self.game_state)
        elif command == "fight":
            # For simplicity, create a random enemy
            enemy = Enemy(
                name="Goblin",
                stats=Stats(health=50, strength=8, intelligence=2, willpower=2, shadow=0),
                abilities=[],
                loot=[]
            )
            self.combat_system.startBattle(enemy)
        elif command == "puzzle":
            self.puzzle_system.presentPuzzle()
        elif command == "quit":
            print("Thanks for playing!")
            exit()
        else:
            print("Unknown command.")

# Entry point
if __name__ == "__main__":
    game = GameEngine()
    game.main_loop()