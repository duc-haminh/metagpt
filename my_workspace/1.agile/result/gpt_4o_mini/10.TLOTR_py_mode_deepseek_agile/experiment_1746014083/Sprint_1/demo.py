
import subprocess
import os
import time
import sys

def run_demo():
    print("Starting Middle-earth Adventure Demo...")
    time.sleep(1)
    
    # Get the path to game.py
    game_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game.py")
    
    # Check if game.py exists
    if not os.path.exists(game_path):
        print("Error: game.py not found!")
        return
        
    print("Running game with sample commands...")
    time.sleep(1)
    
    # Commands to demonstrate
    commands = [
        "look",
        "help",
        "inventory",
        # Add more sample commands based on your game
        "quit"
    ]
    
    # Run the game with input
    process = subprocess.Popen(
        [sys.executable, game_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        bufsize=1
    )
    
    # Send each command with a delay
    for cmd in commands:
        time.sleep(2)  # Wait between commands
        print(f"\n> {cmd}")
        process.stdin.write(cmd + "\n")
        
    # Wait for the process to complete
    stdout, stderr = process.communicate()
    
    if stderr:
        print(f"Errors encountered: {stderr}")
    
    print("\nDemo completed. Run 'python game.py' to play the full game!")

if __name__ == "__main__":
    run_demo()
