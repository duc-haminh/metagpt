class Character:
    def __init__(self, name, dialogue):
        self.name = name
        self.dialogue = dialogue

    def interact(self):
        print(f"You approach {self.name}.")
        self.start_dialogue()

    def start_dialogue(self):
        for line in self.dialogue:
            print(f"{self.name}: {line}")
            player_response = input("Your response: ")
            self.respond_to_player(player_response)

    def respond_to_player(self, input: str):
        # Simple response logic based on player input
        if "hello" in input.lower():
            print(f"{self.name}: Greetings, traveler!")
        elif "quest" in input.lower():
            print(f"{self.name}: I have a task for you, if you are brave enough.")
        else:
            print(f"{self.name}: I do not understand your words.")

# game.py
class Game:
    def __init__(self):
        self.command_parser = CommandParser()
        self.location = Location()
        self.characters = [Character("Gandalf", ["Welcome to Middle-earth!", "What brings you here?"]),
                           Character("Frodo", ["I must carry the Ring to Mordor.", "Will you help me?"])]
        self.inventory = Inventory()
        self.quest = Quest()
        self.combat = Combat()
        self.state = 'exploring'  # Initial state

    def handle_exploring_commands(self, command):
        if command.action == 'go':
            self.location.traverse(command.direction)
        elif command.action == 'take':
            item = command.item
            self.inventory.add_item(item)
        elif command.action == 'talk':
            self.handle_talk_command()
        elif command.action == 'use':
            item = command.item
            self.inventory.use_item(item)
        else:
            print("I don't understand that command.")

    def handle_talk_command(self):
        print("Who would you like to talk to?")
        for i, character in enumerate(self.characters):
            print(f"{i + 1}. {character.name}")
        choice = int(input("Select a character by number: ")) - 1
        if 0 <= choice < len(self.characters):
            self.characters[choice].interact()
        else:
            print("Invalid choice. Please select a valid character.")