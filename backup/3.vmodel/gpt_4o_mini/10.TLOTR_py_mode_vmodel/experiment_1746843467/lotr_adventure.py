# lotr_adventure.py

import json
import random
from colorama import Fore, Style

class GameState:
    def __init__(self):
        self.currentLocation = None
        self.currentCharacter = None
        self.inventory = []
        self.completedQuests = []

class Location:
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.exits = {}
        self.npcs = []

    def add_exit(self, direction, location):
        self.exits[direction] = location

class Character:
    def __init__(self, name, race):
        self.name = name
        self.race = race
        self.skills = {"strength": 10, "agility": 10, "intelligence": 10}
        self.level = 1
        self.health = 100
        self.inventory = []

    def level_up(self):
        self.level += 1
        self.health += 10
        for skill in self.skills:
            self.skills[skill] += 1

class Item:
    def __init__(self, name, description, item_type, effects):
        self.name = name
        self.description = description
        self.type = item_type
        self.effects = effects

class NPC:
    def __init__(self, name):
        self.name = name
        self.dialogue = []
        self.quests = []

    def add_dialogue(self, dialogue_line):
        self.dialogue.append(dialogue_line)

class Quest:
    def __init__(self, title, description):
        self.title = title
        self.description = description
        self.isCompleted = False

class Dialogue:
    def __init__(self):
        self.lines = []
        self.choices = {}

class GameEngine:
    def __init__(self):
        self.currentState = GameState()
        self.currentLocation = None
        self.characterSystem = CharacterSystem()
        self.inventorySystem = InventorySystem()
        self.combatEngine = CombatEngine()
        self.dialogueSystem = DialogueSystem()
        self.locationManager = LocationManager()
        self.saveLoadManager = SaveLoadManager()

    def start_game(self):
        print(Fore.GREEN + "Welcome to the Lord of the Rings: The Text Adventure!" + Style.RESET_ALL)
        self.currentState.currentCharacter = self.characterSystem.create_character()
        self.currentLocation = self.locationManager.initialize_locations()
        self.currentState.currentLocation = self.currentLocation
        self.render_main_screen()

    def render_main_screen(self):
        print(Fore.CYAN + f"\nYou are at {self.currentState.currentLocation.name}." + Style.RESET_ALL)
        print(self.currentState.currentLocation.description)
        self.process_input()

    def process_input(self):
        user_input = input(Fore.YELLOW + "What do you want to do? " + Style.RESET_ALL).strip().lower()
        if user_input in ["quit", "exit"]:
            print("Thanks for playing!")
            return
        elif user_input in self.currentState.currentLocation.exits:
            self.locationManager.update_location(self.currentState.currentLocation.exits[user_input])
            self.render_main_screen()
        elif user_input == "inventory":
            self.inventorySystem.list_items(self.currentState.inventory)
        elif user_input.startswith("talk to "):
            npc_name = user_input.split("talk to ")[1]
            self.dialogueSystem.start_dialogue(npc_name, self.currentState.currentLocation.npcs)
        elif user_input.startswith("fight "):
            opponent_name = user_input.split("fight ")[1]
            self.combatEngine.initiate_combat(opponent_name, self.currentState.currentCharacter)
        else:
            print(Fore.RED + "Invalid action. Try again." + Style.RESET_ALL)
            self.process_input()

class LocationManager:
    def initialize_locations(self):
        shire = Location("The Shire", "A peaceful land inhabited by hobbits.")
        rivendell = Location("Rivendell", "A beautiful elven refuge.")
        mordor = Location("Mordor", "A dark land ruled by Sauron.")

        shire.add_exit("north", rivendell)
        rivendell.add_exit("south", shire)
        rivendell.add_exit("east", mordor)
        mordor.add_exit("west", rivendell)

        return shire

    def update_location(self, new_location):
        print(Fore.GREEN + f"You travel to {new_location.name}." + Style.RESET_ALL)
        self.currentLocation = new_location

class CharacterSystem:
    def create_character(self):
        name = input("Enter your character's name: ")
        race = input("Choose your race (Hobbit, Human, Elf, Dwarf): ").capitalize()
        return Character(name, race)

class InventorySystem:
    def list_items(self, items):
        if not items:
            print("Your inventory is empty.")
        else:
            print("You have the following items:")
            for item in items:
                print(f"- {item.name}: {item.description}")

class CombatEngine:
    def initiate_combat(self, opponent_name, player_character):
        print(Fore.RED + f"Combat initiated with {opponent_name}!" + Style.RESET_ALL)
        # Simplified combat logic
        while player_character.health > 0:
            action = input("Do you want to (attack) or (defend)? ").strip().lower()
            if action == "attack":
                damage = random.randint(5, 15)
                print(f"You attack {opponent_name} for {damage} damage!")
                # Assume opponent takes damage and has health
                break
            elif action == "defend":
                print("You defend yourself.")
                # Implement defense logic
                break
            else:
                print("Invalid action.")

class DialogueSystem:
    def start_dialogue(self, npc_name, npcs):
        for npc in npcs:
            if npc.name.lower() == npc_name.lower():
                print(f"{npc.name} says: {random.choice(npc.dialogue)}")
                return
        print("No such NPC found.")

class SaveLoadManager:
    def save_state(self, game_state):
        with open('save_game.json', 'w') as f:
            json.dump(game_state.__dict__, f)
        print("Game state saved.")

    def load_state(self):
        with open('save_game.json', 'r') as f:
            data = json.load(f)
        print("Game state loaded.")

if __name__ == "__main__":
    game = GameEngine()
    game.start_game()