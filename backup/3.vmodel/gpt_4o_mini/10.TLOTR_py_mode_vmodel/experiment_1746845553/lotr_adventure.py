# lotr_adventure.py

import json
import random
from datetime import datetime

class Item:
    def __init__(self, name, item_type, effect):
        self.name = name
        self.type = item_type
        self.effect = effect

class Character:
    def __init__(self, name, char_class):
        self.name = name
        self.class_type = char_class
        self.level = 1
        self.health = 100
        self.inventory = []
        self.ring_corruption = 0

    def level_up(self):
        self.level += 1
        self.health += 20  # Increase health on level up

    def add_item(self, item):
        self.inventory.append(item)

    def remove_item(self, item_name):
        self.inventory = [item for item in self.inventory if item.name != item_name]

    def list_items(self):
        return [item.name for item in self.inventory]

class Location:
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.exits = {}

    def add_exit(self, direction, location):
        self.exits[direction] = location

class GameState:
    def __init__(self):
        self.current_location = None
        self.current_character = None
        self.saved_states = []

class GameEngine:
    def __init__(self):
        self.current_state = GameState()
        self.locations = []
        self.character_system = CharacterSystem()
        self.inventory_system = InventorySystem()
        self.combat_engine = CombatEngine()
        self.dialogue_system = DialogueSystem()
        self.save_load_manager = SaveLoadManager()

    def start(self):
        self.setup_locations()
        self.current_state.current_location = self.locations[0]  # Start at the first location
        print("Welcome to the Lord of the Rings: The Text Adventure!")
        self.character_system.create_character()
        self.main_game_loop()

    def setup_locations(self):
        shire = Location("Shire", "A peaceful place with rolling hills and hobbit holes.")
        rivendell = Location("Rivendell", "A beautiful elven city nestled in the mountains.")
        mordor = Location("Mordor", "A dark and foreboding land, home to Sauron.")
        
        shire.add_exit("north", rivendell)
        rivendell.add_exit("south", shire)
        rivendell.add_exit("east", mordor)
        mordor.add_exit("west", rivendell)

        self.locations = [shire, rivendell, mordor]

    def main_game_loop(self):
        while True:
            self.describe_location()
            action = input("What would you like to do? ").strip().lower()
            if action == "quit":
                break
            elif action.startswith("go "):
                direction = action.split(" ")[1]
                self.navigate(direction)
            elif action == "inventory":
                print(self.current_state.current_character.list_items())
            elif action == "save":
                self.save_load_manager.save_game_state(self.current_state)
            elif action == "load":
                self.current_state = self.save_load_manager.load_game_state()
            else:
                print("Unknown command.")

    def describe_location(self):
        location = self.current_state.current_location
        print(f"You are at the {location.name}. {location.description}")

    def navigate(self, direction):
        location = self.current_state.current_location
        if direction in location.exits:
            self.current_state.current_location = location.exits[direction]
        else:
            print("You can't go that way.")

class CharacterSystem:
    def create_character(self):
        name = input("Enter your character's name: ")
        char_class = input("Choose your class (Hobbit, Human, Elf, Dwarf): ")
        self.character = Character(name, char_class)
        print(f"Character {name} created as a {char_class}.")

class InventorySystem:
    def add_item(self, character, item):
        character.add_item(item)

    def remove_item(self, character, item_name):
        character.remove_item(item_name)

class CombatEngine:
    def initiate_combat(self, player, enemy):
        print(f"A wild {enemy.name} appears!")
        while player.health > 0 and enemy.health > 0:
            action = input("Do you want to (attack) or (run)? ").strip().lower()
            if action == "attack":
                damage = random.randint(5, 15)
                enemy.health -= damage
                print(f"You dealt {damage} damage to the {enemy.name}.")
                if enemy.health <= 0:
                    print(f"You defeated the {enemy.name}!")
                    break
                # Enemy attacks back
                damage = random.randint(5, 15)
                player.health -= damage
                print(f"The {enemy.name} dealt {damage} damage to you.")
                if player.health <= 0:
                    print("You have been defeated!")
                    break
            elif action == "run":
                print("You ran away!")
                break
            else:
                print("Invalid action.")

class DialogueSystem:
    def start_dialogue(self, character):
        print(f"You talk to {character.name}.")
        # Example dialogue options
        options = ["Ask about the One Ring", "Ask for help", "Goodbye"]
        for i, option in enumerate(options):
            print(f"{i + 1}. {option}")
        choice = int(input("Choose an option: ")) - 1
        if choice == 0:
            print("They tell you about the dangers of the One Ring.")
        elif choice == 1:
            print("They offer to help you on your journey.")
        elif choice == 2:
            print("You say goodbye.")

class SaveLoadManager:
    def save_game_state(self, game_state):
        saved_state = {
            "current_location": game_state.current_location.name,
            "current_character": {
                "name": game_state.current_character.name,
                "class": game_state.current_character.class_type,
                "level": game_state.current_character.level,
                "health": game_state.current_character.health,
                "inventory": [item.name for item in game_state.current_character.inventory]
            },
            "timestamp": datetime.now().isoformat()
        }
        with open("save_game.json", "w") as f:
            json.dump(saved_state, f)
        print("Game saved.")

    def load_game_state(self):
        with open("save_game.json", "r") as f:
            saved_state = json.load(f)
            character = Character(saved_state["current_character"]["name"], saved_state["current_character"]["class"])
            character.level = saved_state["current_character"]["level"]
            character.health = saved_state["current_character"]["health"]
            character.inventory = [Item(name, "generic", "") for name in saved_state["current_character"]["inventory"]]
            game_state = GameState()
            game_state.current_character = character
            # For simplicity, we will not restore the exact location
            return game_state

if __name__ == "__main__":
    game = GameEngine()
    game.start()