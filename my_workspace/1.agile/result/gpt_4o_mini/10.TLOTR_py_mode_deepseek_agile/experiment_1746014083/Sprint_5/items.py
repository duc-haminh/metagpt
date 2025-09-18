class Item:
    def __init__(self, name, description):
        self.name = name
        self.description = description

    def use(self):
        return f"You use the {self.name}. {self.description}"

class HealingPotion(Item):
    def __init__(self):
        super().__init__("Healing Potion", "You feel rejuvenated as the potion restores your health.")

class Sword(Item):
    def __init__(self):
        super().__init__("Sword", "A sharp blade, perfect for combat.")

# game.py
class Game:
    def __init__(self):
        self.command_parser = CommandParser()
        self.location = Location()
        self.character = Character()
        self.inventory = Inventory()
        self.quest = Quest()
        self.combat = Combat()
        self.state = 'exploring'  # Initial state

    def start(self):
        print("Welcome to Middle-earth Adventure!")
        self.game_loop()

    def game_loop(self):
        while True:
            self.render_output()
            user_input = input("> ")
            self.process_input(user_input)

    def process_input(self, input: str):
        command = self.command_parser.parse_command(input)
        if command:
            if self.state == 'exploring':
                self.handle_exploring_commands(command)
            elif self.state == 'in_combat':
                self.handle_combat_commands(command)
            # Add more states as needed

    def handle_exploring_commands(self, command):
        if command.action == 'go':
            self.location.traverse(command.direction)
        elif command.action == 'take':
            item = command.item
            self.inventory.add_item(item)
            print(f"You have taken the {item.name}.")
        elif command.action == 'talk':
            self.character.interact()
        elif command.action == 'use':
            item = command.item
            result = self.inventory.use_item(item)
            print(result)
        else:
            print("I don't understand that command.")

    def handle_combat_commands(self, command):
        if command.action == 'attack':
            result = self.combat.attack(command.enemy)
            print(result)
        elif command.action == 'defend':
            result = self.combat.defend()
            print(result)
        else:
            print("You can't do that in combat.")

    def render_output(self):
        print(self.location.get_description())
        # Additional output rendering can be added here