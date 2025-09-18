# lotr_adventure.py
import os
import sys
import zlib
import base64
import pickle
import hashlib
from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)  # Initialize colorama

# ----------------------------
# Data Structures
# ----------------------------

class GameState:
    def __init__(self):
        self.current_location = "shire"
        self.party = []
        self.inventory = InventoryState()
        self.story_flags = set()
        self.game_time = datetime(3018, 9, 23, 8, 0)
        self.corruption = 0
        self.relationships = {}

class CharacterData:
    def __init__(self, name, race):
        self.name = name
        self.race = race
        self.stats = {
            "Might": 3, "Agility": 3, "Intellect": 3,
            "Willpower": 3, "Charisma": 3
        }
        self.health = 0
        self.corruption = 0
        self.apply_racial_modifiers()
        self.calculate_derived_stats()

    def apply_racial_modifiers(self):
        modifiers = {
            "hobbit": {"Agility": +2, "Willpower": +2, "Might": -1},
            "human": {"Might": +2, "Charisma": +2, "Intellect": -1},
            "elf": {"Agility": +2, "Intellect": +2, "Charisma": -1},
            "dwarf": {"Might": +2, "Willpower": +2, "Agility": -1}
        }
        for stat, val in modifiers[self.race].items():
            self.stats[stat] += val

    def calculate_derived_stats(self):
        self.health = (self.stats["Might"] + self.stats["Willpower"]) * 5

class InventoryState:
    def __init__(self):
        self.items = []
        self.equipped = {}
        self.current_weight = 0
        self.max_weight = 100

    def update_weight(self, corruption_level):
        self.max_weight = 100 + (10 * next((c.stats["Might"] for c in game_state.party if isinstance(c, CharacterData)), 0))
        self.max_weight *= (1 - (corruption_level / 200))

# ----------------------------
# Location Manager
# ----------------------------

class LocationManager:
    def __init__(self):
        self.locations = {
            "shire": {
                "name": "The Shire",
                "description": [
                    "A peaceful hobbit village with round green doors.",
                    "Smoke rises from chimneys in the distance.",
                    "The air smells of pipe-weed and fresh bread."
                ],
                "edges": {"bree": 50, "rivendell": 200},
                "encounters": []
            },
            "bree": {
                "name": "Bree",
                "description": [
                    "A bustling human town with mixed folk.",
                    "The Prancing Pony inn stands in the center.",
                    "Watchful eyes follow your movements."
                ],
                "edges": {"shire": 50, "weathertop": 100},
                "encounters": []
            },
            # ... other locations truncated for brevity
        }

    def move_to_location(self, target):
        if target not in self.locations[game_state.current_location]["edges"]:
            return False
        game_state.current_location = target
        game_state.game_time = game_state.game_time.replace(hour=game_state.game_time.hour+1)
        return True

# ----------------------------
# Core Systems
# ----------------------------

class CombatEngine:
    @staticmethod
    def start_combat(participants):
        pass  # Simplified combat implementation

class DialogueSystem:
    @staticmethod
    def start_conversation(npc_id):
        dialogues = {
            "gandalf": {
                "text": "A wizard is never late, nor is he early. What brings you here?",
                "options": [
                    {"text": "We need your help", "flags": [], "next": "gandalf_help"},
                    {"text": "What's the ring?", "flags": ["knows_ring"], "next": "gandalf_ring"}
                ]
            }
        }
        return dialogues.get(npc_id)

class CorruptionSystem:
    @staticmethod
    def daily_check():
        base_increase = 1 + (3 if "one_ring" in game_state.inventory.items else 0)
        resistance = sum(c.stats["Willpower"] for c in game_state.party) / len(game_state.party)
        game_state.corruption += max(0, base_increase - resistance/5)
        
        if game_state.corruption >= 500:
            game_state.story_flags.add("corrupted_ending")

# ----------------------------
# UI Renderer
# ----------------------------

class UIRenderer:
    @staticmethod
    def display_location():
        loc = location_manager.locations[game_state.current_location]
        print(Fore.GREEN + f"\n== {loc['name']} ==")
        desc_index = min(game_state.corruption // 100, 2)
        print(Fore.YELLOW + loc['description'][desc_index])
        
    @staticmethod
    def show_status():
        print(Fore.CYAN + f"\nTime: {game_state.game_time.strftime('%Y-%m-%d %H:%M')}")
        print(f"Corruption: {game_state.corruption}/500")
        
    @staticmethod
    def process_input():
        return input(Fore.MAGENTA + "\n> ").strip().lower()

# ----------------------------
# Game Initialization
# ----------------------------

def character_creation():
    print(Fore.BLUE + "Create your character:")
    name = input("Name: ")
    race = ""
    while race not in ["hobbit", "human", "elf", "dwarf"]:
        race = input("Race (hobbit/human/elf/dwarf): ").lower()
    
    new_char = CharacterData(name, race)
    points = 15
    stats = list(new_char.stats.keys())
    
    while points > 0:
        print(f"\nPoints left: {points}")
        for stat in stats:
            print(f"{stat}: {new_char.stats[stat]}")
        stat = input("Choose stat to increase: ").title()
        if stat in stats and new_char.stats[stat] < 9:
            new_char.stats[stat] += 1
            points -= 1
    new_char.calculate_derived_stats()
    game_state.party.append(new_char)

# ----------------------------
# Main Game Loop
# ----------------------------

def main():
    global game_state, location_manager
    game_state = GameState()
    location_manager = LocationManager()
    
    print(Fore.RED + "LORD OF THE RINGS: THE TEXT ADVENTURE")
    character_creation()
    
    while True:
        UIRenderer.display_location()
        UIRenderer.show_status()
        
        command = UIRenderer.process_input()
        
        if command.startswith("move"):
            target = command.split()[-1]
            if location_manager.move_to_location(target):
                print(f"Moved to {target}")
                CorruptionSystem.daily_check()
            else:
                print("Can't move there")
        
        elif command == "quit":
            sys.exit()
        else:
            print("Unknown command")

if __name__ == "__main__":
    main()