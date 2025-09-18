# lotr_adventure.py
import json
import os
import random
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from colorama import init, Fore, Style

init(autoreset=True)

# Data Structures
@dataclass
class Location:
    location_id: str
    description: str
    exits: Dict[str, str]
    events: Optional[List[str]] = None

@dataclass
class FellowshipMember:
    name: str
    role: str
    status: str
    location: str

@dataclass
class CharacterAttributes:
    health: int
    stamina: int
    ring_corruption: int
    experience: int
    level: int

@dataclass
class Item:
    item_id: str
    name: str
    description: str
    type: str
    effects: List[str]

@dataclass
class GameState:
    current_location: str
    player_attributes: CharacterAttributes
    inventory: List[Item]
    fellowship: List[FellowshipMember]
    ring_corruption: int
    quest_flags: Dict[str, bool]
    story_progress: str

@dataclass
class DialogueNode:
    node_id: str
    npc_text: str
    response_options: List[Dict]

# Modules
class UIRenderer:
    def render_text(self, text, color=None):
        if color == 'red':
            print(Fore.RED + text)
        elif color == 'green':
            print(Fore.GREEN + text)
        elif color == 'yellow':
            print(Fore.YELLOW + text)
        elif color == 'blue':
            print(Fore.BLUE + text)
        else:
            print(text)

    def display_options(self, options):
        for idx, option in enumerate(options, 1):
            print(f"{idx}. {option}")
        choice = self.capture_input(len(options))
        return choice

    def capture_input(self, num_options=None):
        while True:
            inp = input("> ").strip()
            if inp.isdigit():
                num = int(inp)
                if num_options is None or 1 <= num <= num_options:
                    return num
            print("Invalid input. Please enter a number.")

    def update_status(self, character: CharacterAttributes):
        print(Fore.CYAN + f"Health: {character.health}")
        print(Fore.CYAN + f"Stamina: {character.stamina}")
        print(Fore.MAGENTA + f"Ring Corruption: {character.ring_corruption}")

class SaveLoadManager:
    def save_game(self, state: GameState, filename='savegame.json'):
        data = {
            'current_location': state.current_location,
            'player_attributes': vars(state.player_attributes),
            'inventory': [vars(item) for item in state.inventory],
            'fellowship': [vars(member) for member in state.fellowship],
            'ring_corruption': state.ring_corruption,
            'quest_flags': state.quest_flags,
            'story_progress': state.story_progress
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)

    def load_game(self, filename='savegame.json'):
        if not os.path.exists(filename):
            return None
        with open(filename, 'r') as f:
            data = json.load(f)
        player_attrs = CharacterAttributes(**data['player_attributes'])
        inventory = [Item(**item) for item in data['inventory']]
        fellowship = [FellowshipMember(**member) for member in data['fellowship']]
        state = GameState(
            current_location=data['current_location'],
            player_attributes=player_attrs,
            inventory=inventory,
            fellowship=fellowship,
            ring_corruption=data['ring_corruption'],
            quest_flags=data['quest_flags'],
            story_progress=data['story_progress']
        )
        return state

class LocationManager:
    def __init__(self, locations):
        self.locations = {loc.location_id: loc for loc in locations}
        self.current_location_id = None

    def set_location(self, location_id):
        if location_id in self.locations:
            self.current_location_id = location_id
        else:
            raise ValueError("Invalid location ID")

    def get_location(self):
        return self.locations.get(self.current_location_id)

    def move(self, direction):
        current_loc = self.get_location()
        if direction in current_loc.exits:
            self.set_location(current_loc.exits[direction])
            return True
        return False

class CharacterSystem:
    def __init__(self, game_state: GameState):
        self.state = game_state

    def update_attributes(self, health=None, stamina=None, ring_corruption=None):
        attrs = self.state.player_attributes
        if health is not None:
            attrs.health = max(0, min(100, health))
        if stamina is not None:
            attrs.stamina = max(0, min(100, stamina))
        if ring_corruption is not None:
            self.state.ring_corruption = max(0, min(100, ring_corruption))
            attrs.ring_corruption = self.state.ring_corruption

    def get_attributes(self):
        return self.state.player_attributes

class InventorySystem:
    def __init__(self, game_state: GameState):
        self.state = game_state

    def add_item(self, item: Item):
        self.state.inventory.append(item)

    def remove_item(self, item_id):
        self.state.inventory = [item for item in self.state.inventory if item.item_id != item_id]

    def use_item(self, item_id):
        for item in self.state.inventory:
            if item.item_id == item_id:
                # Implement effects
                return item
        return None

    def list_inventory(self):
        return self.state.inventory

class CombatEngine:
    def __init__(self, ui: UIRenderer):
        self.ui = ui

    def start_combat(self, player: CharacterAttributes, enemies: List[Dict]):
        combat_log = []
        combatants = []
        # Player as combatant
        combatants.append({
            'id': 'player',
            'name': 'You',
            'health': player.health,
            'attack': 10 + player.level * 2,
            'defense': 5 + player.level,
            'status': 'normal'
        })
        # Enemies
        for idx, enemy in enumerate(enemies):
            combatants.append(enemy)

        turn_order = [c['id'] for c in combatants]
        random.shuffle(turn_order)

        combat_ongoing = True
        while combat_ongoing:
            for cid in turn_order:
                combatant = next(c for c in combatants if c['id'] == cid)
                if combatant['health'] <= 0:
                    continue
                if cid == 'player':
                    # Player turn
                    self.ui.render_text("Your turn. Choose an action:")
                    choice = self.ui.display_options(['Attack', 'Defend', 'Use Item', 'Flee'])
                    if choice == 1:
                        # Attack
                        target = next(c for c in combatants if c['id'] != 'player' and c['health'] > 0)
                        damage = max(0, combatant['attack'] - target['defense'])
                        target['health'] -= damage
                        combat_log.append(f"You attack {target['name']} for {damage} damage.")
                        self.ui.render_text(f"You attack {target['name']} for {damage} damage.")
                    elif choice == 2:
                        # Defend
                        combatant['defense'] += 2
                        combat_log.append("You brace for the next attack.")
                        self.ui.render_text("You brace for the next attack.")
                    elif choice == 3:
                        # Use item - for simplicity, skip implementation
                        self.ui.render_text("No items to use.")
                    elif choice == 4:
                        # Flee
                        self.ui.render_text("You fled the combat.")
                        combat_ongoing = False
                        break
                else:
                    # Enemy turn
                    damage = max(0, combatant['attack'] - 5)
                    self.state.player_attributes.health -= damage
                    combat_log.append(f"{combatant['name']} attacks you for {damage} damage.")
                    self.ui.render_text(f"{combatant['name']} attacks you for {damage} damage.")
                    if self.state.player_attributes.health <= 0:
                        self.ui.render_text("You have been defeated!", color='red')
                        combat_ongoing = False
                        break
            # Check if all enemies defeated
            enemies_alive = any(c['health'] > 0 for c in combatants if c['id'] != 'player')
            if not enemies_alive:
                self.ui.render_text("You won the combat!", color='green')
                combat_ongoing = False
        return

class DialogueSystem:
    def __init__(self, ui: UIRenderer):
        self.ui = ui
        self.nodes = self.load_dialogue_nodes()

    def load_dialogue_nodes(self):
        # For simplicity, define inline
        nodes = {
            'gandalf_intro': {
                'node_id': 'gandalf_intro',
                'npc_text': "Greetings, traveler. Will you help us in our quest?",
                'response_options': [
                    {'option_text': "Yes, I will help.", 'next_node': 'gandalf_help', 'consequences': []},
                    {'option_text': "No, I must decline.", 'next_node': 'gandalf_decline', 'consequences': []}
                ]
            },
            'gandalf_help': {
                'node_id': 'gandalf_help',
                'npc_text': "Excellent! The fate of Middle-earth depends on you.",
                'response_options': []
            },
            'gandalf_decline': {
                'node_id': 'gandalf_decline',
                'npc_text': "Very well. Safe travels.",
                'response_options': []
            }
        }
        return nodes

    def start_dialogue(self, node_id):
        current_node = self.nodes.get(node_id)
        while current_node:
            self.ui.render_text(current_node['npc_text'])
            options = [opt['option_text'] for opt in current_node['response_options']]
            if options:
                choice = self.ui.display_options(options)
                selected_option = current_node['response_options'][choice - 1]
                next_node_id = selected_option['next_node']
                # Apply consequences if any
                current_node = self.nodes.get(next_node_id)
            else:
                break

class RingMechanics:
    def __init__(self, character_system: CharacterSystem):
        self.character_system = character_system

    def adjust_corruption(self, amount):
        current = self.character_system.state.player_attributes.ring_corruption
        new_level = max(0, min(100, current + amount))
        self.character_system.update_attributes(ring_corruption=new_level)
        # Check thresholds
        thresholds = {
            'low': 25,
            'medium': 50,
            'high': 75,
            'max': 100
        }
        if new_level >= thresholds['max']:
            return 'max'
        elif new_level >= thresholds['high']:
            return 'high'
        elif new_level >= thresholds['medium']:
            return 'medium'
        elif new_level >= thresholds['low']:
            return 'low'
        return 'none'

# Main Game Engine Core
class GameEngine:
    def __init__(self):
        self.ui = UIRenderer()
        self.save_load = SaveLoadManager()
        self.locations = self.load_locations()
        self.location_manager = LocationManager(self.locations)
        self.game_state = self.initialize_game_state()
        self.character_system = CharacterSystem(self.game_state)
        self.inventory_system = InventorySystem(self.game_state)
        self.dialogue_system = DialogueSystem(self.ui)
        self.ring_mechanics = RingMechanics(self.character_system)
        self.combat_engine = CombatEngine(self.ui)
        self.running = True

    def load_locations(self):
        # For simplicity, define inline
        locs = [
            Location(
                location_id='shire',
                description='You are in the peaceful Shire. Rolling hills and hobbit holes surround you.',
                exits={'north': 'rivendell', 'east': 'bree'}
            ),
            Location(
                location_id='rivendell',
                description='Elven refuge nestled in the mountains. Wisdom and serenity abound.',
                exits={'south': 'shire'}
            ),
            Location(
                location_id='bree',
                description='A bustling town at the crossroads. Travelers from all over.',
                exits={'west': 'shire'}
            )
        ]
        return locs

    def initialize_game_state(self):
        # Attempt to load saved game
        state = self.save_load.load_game()
        if state:
            self.location_manager.set_location(state.current_location)
            return state
        else:
            # New game setup
            # Choose race
            self.ui.render_text("Choose your race:")
            race_choice = self.ui.display_options(['Hobbit', 'Human', 'Elf', 'Dwarf'])
            race = ['Hobbit', 'Human', 'Elf', 'Dwarf'][race_choice - 1]
            # Create character attributes
            attrs = CharacterAttributes(
                health=100,
                stamina=100,
                ring_corruption=0,
                experience=0,
                level=1
            )
            # Starting location
            self.location_manager.set_location('shire')
            # Inventory with One Ring
            ring = Item(
                item_id='one_ring',
                name='The One Ring',
                description='A mysterious ring of power.',
                type='artifact',
                effects=['corruption']
            )
            inventory = [ring]
            # Fellowship
            fellowship = [
                FellowshipMember('Gandalf', 'Wizard', 'Active', 'rivendell'),
                FellowshipMember('Aragorn', 'Ranger', 'Active', 'bree')
            ]
            # Quest flags
            quest_flags = {}
            # Story progress
            story_progress = 'start'
            return GameState(
                current_location='shire',
                player_attributes=attrs,
                inventory=inventory,
                fellowship=fellowship,
                ring_corruption=0,
                quest_flags=quest_flags,
                story_progress=story_progress
            )

    def main_loop(self):
        self.ui.render_text("Welcome to the Lord of the Rings Text Adventure!")
        while self.running:
            loc = self.location_manager.get_location()
            self.ui.render_text(f"\nLocation: {loc.description}")
            self.ui.render_text("Exits: " + ', '.join(loc.exits.keys()))
            self.ui.update_status(self.game_state.player_attributes)
            self.ui.render_text("What would you like to do?")
            options = ['Move', 'Interact', 'Inventory', 'Save Game', 'Load Game', 'Quit']
            choice = self.ui.display_options(options)
            if choice == 1:
                self.handle_move()
            elif choice == 2:
                self.handle_interact()
            elif choice == 3:
                self.handle_inventory()
            elif choice == 4:
                self.save_load.save_game(self.game_state)
                self.ui.render_text("Game saved.")
            elif choice == 5:
                loaded_state = self.save_load.load_game()
                if loaded_state:
                    self.game_state = loaded_state
                    self.location_manager.set_location(loaded_state.current_location)
                    self.character_system = CharacterSystem(self.game_state)
                    self.inventory_system = InventorySystem(self.game_state)
                    self.ui.render_text("Game loaded.")
                else:
                    self.ui.render_text("No save file found.")
            elif choice == 6:
                self.ui.render_text("Thanks for playing!")
                self.running = False
            # Check for game-ending conditions
            if self.game_state.player_attributes.health <= 0:
                self.ui.render_text("You have perished. Game Over.", color='red')
                self.running = False
            if self.game_state.ring_corruption >= 100:
                self.ui.render_text("The Ring's corruption has consumed you. Game Over.", color='red')
                self.running = False

    def handle_move(self):
        loc = self.location_manager.get_location()
        self.ui.render_text("Where would you like to go?")
        options = list(loc.exits.keys())
        choice = self.ui.display_options(options)
        direction = options[choice - 1]
        success = self.location_manager.move(direction)
        if success:
            self.ui.render_text(f"You move {direction}.")
            # Trigger location-specific events if any
            # For simplicity, skip event scripts
        else:
            self.ui.render_text("You can't go that way.")

    def handle_interact(self):
        loc = self.location_manager.get_location()
        # For simplicity, only implement dialogue with Gandalf at Rivendell
        if loc.location_id == 'rivendell':
            self.dialogue_system.start_dialogue('gandalf_intro')
            # Based on dialogue, possibly update story
        else:
            self.ui.render_text("There's nothing to interact with here.")

    def handle_inventory(self):
        inventory = self.inventory_system.list_inventory()
        if not inventory:
            self.ui.render_text("Your inventory is empty.")
            return
        self.ui.render_text("Your inventory:")
        options = [item.name for item in inventory]
        choice = self.ui.display_options(options)
        selected_item = inventory[choice - 1]
        self.ui.render_text(f"Selected: {selected_item.name}")
        # Use or drop item
        action_choice = self.ui.display_options(['Use', 'Drop', 'Back'])
        if action_choice == 1:
            self.use_item(selected_item)
        elif action_choice == 2:
            self.inventory_system.remove_item(selected_item.item_id)
            self.ui.render_text(f"{selected_item.name} dropped.")
        else:
            return

    def use_item(self, item: Item):
        if item.item_id == 'one_ring':
            # Increase corruption
            new_level = self.game_state.player_attributes.ring_corruption + 10
            self.character_system.update_attributes(ring_corruption=new_level)
            self.ui.render_text("You put on the One Ring. Its power affects you.")
            # Adjust ring mechanics
            level = self.ring_mechanics.adjust_corruption(10)
            if level == 'max':
                self.ui.render_text("The Ring's influence is overwhelming. You are consumed.", color='red')
                self.game_state.player_attributes.health = 0
        else:
            self.ui.render_text(f"You use {item.name}, but nothing happens.")

# Run the game
if __name__ == "__main__":
    game = GameEngine()
    game.main_loop()