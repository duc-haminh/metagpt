# lotr_adventure.py

import json
import random
from typing import List, Dict, Callable

class Item:
    def __init__(self, name: str, item_type: str, description: str, effect: Callable = None):
        self.name = name
        self.type = item_type
        self.description = description
        self.effect = effect

class Character:
    def __init__(self, name: str, char_class: str):
        self.name = name
        self.class_type = char_class
        self.health = 100
        self.strength = 10
        self.defense = 5
        self.experience = 0
        self.inventory: List[Item] = []

class Location:
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.exits: Dict[str, 'Location'] = {}
        self.npcs: List['NPC'] = []
        self.items: List[Item] = []

class NPC:
    def __init__(self, name: str, dialogue: List[str]):
        self.name = name
        self.dialogue = dialogue

class Quest:
    def __init__(self, title: str, description: str):
        self.title = title
        self.description = description
        self.is_completed = False

class GameState:
    def __init__(self):
        self.current_character: Character = None
        self.current_location: Location = None
        self.saved_items: List[Item] = []
        self.saved_quests: List[Quest] = []

class GameEngine:
    def __init__(self):
        self.state = GameState()
        self.location_manager = LocationManager(self)
        self.character_system = CharacterSystem(self)
        self.inventory_system = InventorySystem(self)
        self.combat_engine = CombatEngine(self)
        self.dialogue_system = DialogueSystem(self)
        self.save_load_manager = SaveLoadManager(self)
        self.ui_renderer = UIRenderer(self)

    def startGame(self):
        print("Welcome to the Lord of the Rings: The Text Adventure!")
        name = input("Enter your character's name: ")
        char_class = input("Choose your class (Hobbit, Human, Elf, Dwarf): ")
        self.state.current_character = self.character_system.createCharacter(name, char_class)
        self.state.current_location = self.location_manager.loadInitialLocation()
        self.ui_renderer.renderLocation()

    def processInput(self, input: str):
        input = input.lower()
        if input.startswith("go "):
            direction = input[3:]
            self.location_manager.navigateTo(direction)
        elif input.startswith("take "):
            item_name = input[5:]
            self.inventory_system.addItem(item_name)
        elif input.startswith("talk to "):
            npc_name = input[8:]
            self.dialogue_system.startDialogue(npc_name)
        elif input == "inventory":
            self.ui_renderer.renderInventory()
        elif input == "save":
            self.save_load_manager.saveGame("savefile.json")
        elif input == "load":
            self.save_load_manager.loadGame("savefile.json")
        else:
            print("Unknown command.")
        self.ui_renderer.renderLocation()

class LocationManager:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine
        self.locations = self.createLocations()

    def createLocations(self) -> Dict[str, Location]:
        shire = Location("Shire", "A peaceful place with rolling hills and hobbit holes.")
        rivendell = Location("Rivendell", "A beautiful elven refuge surrounded by mountains.")
        mordor = Location("Mordor", "A dark and foreboding land ruled by Sauron.")
        
        shire.exits = {"north": rivendell}
        rivendell.exits = {"south": shire, "east": mordor}
        mordor.exits = {"west": rivendell}

        return {
            "shire": shire,
            "rivendell": rivendell,
            "mordor": mordor
        }

    def loadInitialLocation(self) -> Location:
        return self.locations["shire"]

    def navigateTo(self, direction: str):
        current_location = self.game_engine.state.current_location
        if direction in current_location.exits:
            new_location = current_location.exits[direction]
            self.game_engine.state.current_location = new_location
            print(f"You travel to {new_location.name}.")
        else:
            print("You can't go that way.")

class CharacterSystem:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine

    def createCharacter(self, name: str, char_class: str) -> Character:
        return Character(name, char_class)

class InventorySystem:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine

    def addItem(self, item_name: str):
        item = Item(item_name, "general", f"A generic item named {item_name}.")
        self.game_engine.state.current_character.inventory.append(item)
        print(f"You have taken {item_name}.")

    def listItems(self) -> List[Item]:
        return self.game_engine.state.current_character.inventory

class CombatEngine:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine

    def initiateCombat(self, opponent: Character):
        print(f"Combat initiated with {opponent.name}!")
        # Combat logic here...

    def calculateDamage(self, attacker: Character, defender: Character) -> int:
        damage = max(0, attacker.strength - defender.defense)
        return damage

class DialogueSystem:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine

    def startDialogue(self, npc_name: str):
        # For simplicity, we will just print a dialogue
        print(f"You talk to {npc_name}.")
        # Dialogue logic here...

class SaveLoadManager:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine

    def saveGame(self, save_file: str):
        with open(save_file, 'w') as f:
            json.dump(self.game_engine.state.__dict__, f)
        print("Game saved.")

    def loadGame(self, save_file: str):
        with open(save_file, 'r') as f:
            data = json.load(f)
            self.game_engine.state.__dict__.update(data)
        print("Game loaded.")

class UIRenderer:
    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine

    def renderLocation(self):
        location = self.game_engine.state.current_location
        print(f"\nYou are at {location.name}. {location.description}")

    def renderInventory(self):
        items = self.game_engine.state.current_character.inventory
        if items:
            print("Your inventory contains:")
            for item in items:
                print(f"- {item.name}")
        else:
            print("Your inventory is empty.")

if __name__ == "__main__":
    game = GameEngine()
    game.startGame()
    while True:
        user_input = input("> ")
        game.processInput(user_input)