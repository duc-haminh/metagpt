# lotr_adventure.py

import json
import random
from colorama import Fore, Style

class Character:
    def __init__(self, race, skills):
        self.race = race
        self.skills = skills
        self.health = 100
        self.experience = 0
        self.level = 1

class Item:
    def __init__(self, id, name, description, item_type, effect):
        self.id = id
        self.name = name
        self.description = description
        self.type = item_type
        self.effect = effect

class Location:
    def __init__(self, id, name, description, available_actions, connected_locations):
        self.id = id
        self.name = name
        self.description = description
        self.available_actions = available_actions
        self.connected_locations = connected_locations

class GameState:
    def __init__(self):
        self.character = None
        self.inventory = []
        self.current_location = None
        self.progress = 0

class GameEngine:
    def __init__(self):
        self.game_state = GameState()
        self.locations = {}
        self.combat_active = False

    def initializeGame(self):
        self.loadLocations()
        print(Fore.GREEN + "Game Initialized!" + Style.RESET_ALL)

    def startGame(self):
        self.game_state.character = self.createCharacter()
        self.game_state.current_location = self.locations['shire']
        self.updateGameState()

    def updateGameState(self):
        print(self.getLocationDescription())
        self.showInventory()
        self.showAvailableActions()

    def transitionToState(self, state):
        if state == "combat":
            self.startCombat()
        elif state == "dialogue":
            self.startDialogue()

    def createCharacter(self):
        race = input("Choose your race (hobbit, human, elf, dwarf): ").lower()
        skills = input("Enter your skills (comma separated): ").split(",")
        return Character(race, [skill.strip() for skill in skills])

    def loadLocations(self):
        self.locations['shire'] = Location('shire', 'The Shire', 'A peaceful land of hobbits.', ['explore', 'go to Rivendell'], ['rivendell'])
        self.locations['rivendell'] = Location('rivendell', 'Rivendell', 'A beautiful elven refuge.', ['explore', 'go to Mordor'], ['mordor'])
        self.locations['mordor'] = Location('mordor', 'Mordor', 'A dark land ruled by Sauron.', ['explore', 'go to Shire'], ['shire'])

    def getLocationDescription(self):
        return self.game_state.current_location.description

    def showInventory(self):
        print("Inventory: " + ", ".join([item.name for item in self.game_state.inventory]))

    def showAvailableActions(self):
        print("Available Actions: " + ", ".join(self.game_state.current_location.available_actions))

    def startCombat(self):
        enemy = Character("Orc", ["attack"])
        self.combat_active = True
        while self.combat_active:
            action = input("Choose your action (attack, flee): ").lower()
            if action == "attack":
                self.performAction(action, enemy)
            elif action == "flee":
                print("You fled the battle!")
                self.combat_active = False

    def performAction(self, action, enemy):
        if action == "attack":
            damage = random.randint(10, 30)
            enemy.health -= damage
            print(f"You dealt {damage} damage to the enemy. Enemy health: {enemy.health}")
            if enemy.health <= 0:
                print("You defeated the enemy!")
                self.combat_active = False

    def startDialogue(self):
        print("You encounter Gandalf. He offers you advice.")

class InventorySystem:
    def __init__(self):
        self.items = []

    def addItem(self, item):
        self.items.append(item)
        print(f"Added {item.name} to inventory.")

    def removeItem(self, item_id):
        self.items = [item for item in self.items if item.id != item_id]

    def getInventoryItems(self):
        return self.items

    def useItem(self, item_id):
        for item in self.items:
            if item.id == item_id:
                print(f"Using {item.name}.")
                item.effect()
                break

class SaveLoadManager:
    def saveGame(self, game_state):
        with open('save_game.json', 'w') as f:
            json.dump(game_state.__dict__, f)
        print("Game saved.")

    def loadGame(self):
        with open('save_game.json', 'r') as f:
            data = json.load(f)
            game_state = GameState()
            game_state.__dict__ = data
            print("Game loaded.")
            return game_state

def main():
    engine = GameEngine()
    engine.initializeGame()
    engine.startGame()

if __name__ == "__main__":
    main()