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
        elif command.action == 'talk':
            self.character.interact()
        elif command.action == 'use':
            item = command.item
            self.inventory.use_item(item)
        else:
            print("I don't understand that command.")

    def handle_combat_commands(self, command):
        if command.action == 'attack':
            self.combat.engage(command.enemy)
        else:
            print("You can't do that in combat.")

    def render_output(self):
        print(self.location.get_description())
        # Additional output rendering can be added here

# utils.py
class Command:
    def __init__(self, action, direction=None, item=None, enemy=None):
        self.action = action
        self.direction = direction
        self.item = item
        self.enemy = enemy

class CommandParser:
    def parse_command(self, input: str) -> Command:
        tokens = input.split()
        if not tokens:
            return None
        action = tokens[0]
        if action == 'go':
            direction = tokens[1] if len(tokens) > 1 else None
            return Command(action, direction)
        elif action == 'take':
            item = tokens[1] if len(tokens) > 1 else None
            return Command(action, item=item)
        elif action == 'talk':
            return Command(action)
        elif action == 'use':
            item = tokens[1] if len(tokens) > 1 else None
            return Command(action, item=item)
        elif action == 'attack':
            enemy = tokens[1] if len(tokens) > 1 else None
            return Command(action, enemy=enemy)
        else:
            return None