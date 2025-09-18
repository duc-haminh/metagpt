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
    def __init__(self, name, character_class):
        self.name = name
        self.level = 1
        self.health = 100
        self.inventory = []
        self.corruption_level = 0
        self.character_class = character_class

    def level_up(self):
        self.level += 1
        self.health += 10  # Increase health on level up

    def manage_corruption(self):
        if self.corruption_level > 50:
            print(f"{self.name} is feeling the effects of the Ring's corruption!")
            self.health -= 5  # Corruption reduces health

class Location:
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.exits = []

    def add_exit(self, location):
        self.exits.append(location)

class Combat:
    def __init__(self, player):
        self.player = player
        self.enemies = []
        self.turn_order = [player]

    def add_enemy(self, enemy):
        self.enemies.append(enemy)
        self.turn_order.append(enemy)

class GameState:
    def __init__(self):
        self.current_character = None
        self.current_location = None
        self.inventory = []
        self.combat_state = None

class GameEngine:
    def __init__(self):
        self.game_state = GameState()
        self.locations = self.create_locations()
        self.current_location = None

    def create_locations(self):
        shire = Location("Shire", "A peaceful place with rolling hills and hobbit holes.")
        rivendell = Location("Rivendell", "A beautiful elven city nestled in the mountains.")
        mordor = Location("Mordor", "A dark and foreboding land, home to Sauron.")
        
        shire.add_exit(rivendell)
        rivendell.add_exit(mordor)
        
        return [shire, rivendell, mordor]

    def start(self):
        print("Welcome to the Lord of the Rings: The Text Adventure!")
        self.create_character()
        self.current_location = self.locations[0]
        self.game_loop()

    def create_character(self):
        name = input("Enter your character's name: ")
        character_class = input("Choose your class (Hobbit, Human, Elf, Dwarf): ")
        self.game_state.current_character = Character(name, character_class)

    def game_loop(self):
        while True:
            print(self.current_location.description)
            command = input("What do you want to do? (navigate, inventory, save, load, quit): ").strip().lower()
            if command == "navigate":
                self.navigate()
            elif command == "inventory":
                self.show_inventory()
            elif command == "save":
                self.save_game()
            elif command == "load":
                self.load_game()
            elif command == "quit":
                print("Thank you for playing!")
                break

    def navigate(self):
        print("Available exits:")
        for exit in self.current_location.exits:
            print(f"- {exit.name}")
        choice = input("Where do you want to go? ").strip()
        for exit in self.current_location.exits:
            if exit.name.lower() == choice.lower():
                self.current_location = exit
                return
        print("You can't go that way!")

    def show_inventory(self):
        print("Your inventory:")
        for item in self.game_state.current_character.inventory:
            print(f"- {item.name} ({item.type})")
        if not self.game_state.current_character.inventory:
            print("Your inventory is empty.")

    def save_game(self):
        with open('save_game.json', 'w') as f:
            json.dump(self.game_state.__dict__, f)
        print("Game saved!")

    def load_game(self):
        with open('save_game.json', 'r') as f:
            data = json.load(f)
            self.game_state.__dict__ = data
        print("Game loaded!")

if __name__ == "__main__":
    game = GameEngine()
    game.start()