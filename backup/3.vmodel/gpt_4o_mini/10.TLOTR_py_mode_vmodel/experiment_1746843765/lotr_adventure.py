# lotr_adventure.py

import json
import random
from colorama import Fore, Style

class Item:
    def __init__(self, name, item_type, effect):
        self.name = name
        self.type = item_type
        self.effect = effect

class Character:
    def __init__(self, name, level=1, health=100, inventory=None, corruption_level=0):
        self.name = name
        self.level = level
        self.health = health
        self.inventory = inventory if inventory is not None else []
        self.corruption_level = corruption_level

    def level_up(self):
        self.level += 1
        self.health += 20  # Increase health on level up

class Location:
    def __init__(self, name, description, exits):
        self.name = name
        self.description = description
        self.exits = exits

class NPC:
    def __init__(self, name, dialogue):
        self.name = name
        self.dialogue = dialogue

class GameEngine:
    def __init__(self):
        self.current_state = "Main Menu"
        self.player_character = None
        self.current_location = None

    def start(self):
        self.current_state = "In Game"
        print(Fore.GREEN + "Welcome to the Lord of the Rings: The Text Adventure!" + Style.RESET_ALL)
        self.player_character = CharacterSystem.create_character()
        self.current_location = LocationManager.locations[0]  # Start at the first location
        self.play()

    def play(self):
        while self.current_state == "In Game":
            print(LocationManager.get_description())
            action = UIRenderer.get_input("What would you like to do? (explore, inventory, save, quit) ")
            if action == "explore":
                LocationManager.explore()
            elif action == "inventory":
                CharacterSystem.manage_inventory(self.player_character)
            elif action == "save":
                SaveLoadManager.save_game(self)
            elif action == "quit":
                self.current_state = "Quit"
                print("Thank you for playing!")

class LocationManager:
    locations = [
        Location("Shire", "A peaceful place with rolling hills and hobbit holes.", {}),
        Location("Rivendell", "A beautiful elven city with waterfalls and trees.", {}),
        Location("Mordor", "A dark and foreboding land, home to the Dark Lord.", {})
    ]

    @staticmethod
    def explore():
        print("You explore the area...")
        # Here you can add more exploration logic

    @staticmethod
    def get_description():
        return f"You are in {GameEngine.current_location.name}. {GameEngine.current_location.description}"

class CharacterSystem:
    @staticmethod
    def create_character():
        name = UIRenderer.get_input("Enter your character's name: ")
        character_class = UIRenderer.get_input("Choose your class (hobbit, human, elf, dwarf): ")
        return Character(name=name)

    @staticmethod
    def manage_inventory(character):
        print("Your inventory contains:")
        for item in character.inventory:
            print(f"- {item.name} ({item.type})")
        action = UIRenderer.get_input("Would you like to add or remove an item? (add/remove/exit) ")
        if action == "add":
            item_name = UIRenderer.get_input("Enter the item name: ")
            character.inventory.append(Item(item_name, "Misc", "No effect"))
        elif action == "remove":
            item_name = UIRenderer.get_input("Enter the item name to remove: ")
            character.inventory = [item for item in character.inventory if item.name != item_name]

class SaveLoadManager:
    save_file_path = "save_game.json"

    @staticmethod
    def save_game(game_engine):
        with open(SaveLoadManager.save_file_path, 'w') as f:
            json.dump({
                'player_character': {
                    'name': game_engine.player_character.name,
                    'level': game_engine.player_character.level,
                    'health': game_engine.player_character.health,
                    'corruption_level': game_engine.player_character.corruption_level,
                    'inventory': [{'name': item.name, 'type': item.type, 'effect': item.effect} for item in game_engine.player_character.inventory]
                },
                'current_location': game_engine.current_location.name
            }, f)
        print("Game saved!")

    @staticmethod
    def load_game():
        with open(SaveLoadManager.save_file_path, 'r') as f:
            data = json.load(f)
            character = Character(
                name=data['player_character']['name'],
                level=data['player_character']['level'],
                health=data['player_character']['health'],
                corruption_level=data['player_character']['corruption_level'],
                inventory=[Item(item['name'], item['type'], item['effect']) for item in data['player_character']['inventory']]
            )
            GameEngine.player_character = character
            # Load current location logic here

class UIRenderer:
    @staticmethod
    def render_text(text):
        print(text)

    @staticmethod
    def get_input(prompt):
        return input(prompt)

if __name__ == "__main__":
    game = GameEngine()
    game.start()