class Location:
    def __init__(self, name, description, exits):
        self.name = name
        self.description = description
        self.exits = exits  # A dictionary of exits with directions as keys

    def get_description(self):
        return f"{self.name}\n\n{self.description}\n\nExits: {', '.join(self.exits.keys())}"

    def traverse(self, direction):
        if direction in self.exits:
            return self.exits[direction]
        else:
            return "You can't go that way."

# Example locations
shire = Location(
    name="The Shire",
    description="A peaceful land filled with rolling hills, lush gardens, and hobbit holes. The air is filled with the scent of pipe-weed and fresh-baked bread.",
    exits={"north": "Hobbiton", "south": "Bree"}
)

mordor = Location(
    name="Mordor",
    description="A dark and foreboding land, dominated by the ominous Mount Doom. The air is thick with ash, and the ground is scorched and barren.",
    exits={"east": "Mount Doom", "west": "Gorgoroth"}
)

# Add more locations as needed