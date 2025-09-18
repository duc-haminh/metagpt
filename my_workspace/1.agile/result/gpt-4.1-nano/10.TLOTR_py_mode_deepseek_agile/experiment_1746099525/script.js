// script.js
const gameState = {
  currentLocation: null,
  locations: {},
  inventory: [],
  quests: [],
  inDialogue: false,
  inCombat: false,
  playerHP: 100,
  enemyHP: 100,
  activeDialogue: null,
  activeChoices: [],
  activeEnemy: null,
};

// Initialize game
function initGame() {
  loadGameContent();
  renderLocation();
  updateQuestIndicator();
  setupEventListeners();
}

// Load static content data
function loadGameContent() {
  // For simplicity, define some locations, characters, and items inline
  gameState.locations = {
    "rivendell": {
      description: "You stand in the serene valley of Rivendell, surrounded by ancient trees and elven architecture.",
      hotspots: [
        { id: "mystic-pond", x: "20%", y: "50%", description: "A shimmering pond with mystical properties.", target: "mystic-pond" },
        { id: "elrond", x: "80%", y: "30%", description: "Elrond, the Lord of Rivendell, awaits.", target: "elrond" }
      ]
    },
    "mystic-pond": {
      description: "The pond glows with an ethereal light. It seems to whisper secrets.",
      hotspots: []
    },
    "elrond": {
      description: "Elrond greets you warmly. 'Welcome, traveler. Your journey is just beginning.'",
      hotspots: []
    }
  };
  // Set starting location
  gameState.currentLocation = "rivendell";
}

// Render current location view
function renderLocation() {
  const location = gameState.locations[gameState.currentLocation];
  const explorationView = document.getElementById('exploration-view');
  // Clear existing hotspots
  explorationView.innerHTML = '';
  // Set background image based on location (placeholder)
  // For real assets, dynamically load images
  // Add hotspots
  location.hotspots.forEach(h => {
    const hotspot = document.createElement('div');
    hotspot.className = 'hotspot';
    hotspot.style.left = h.x;
    hotspot.style.top = h.y;
    hotspot.title = h.description;
    hotspot.addEventListener('click', () => handleHotspotClick(h.target));
    explorationView.appendChild(hotspot);
  });
  // Optionally, display location description somewhere
  // For now, can be shown in console or as a temporary overlay
  console.log(location.description);
}

// Handle hotspot clicks
function handleHotspotClick(targetId) {
  if (targetId === 'elrond') {
    startDialogue([
      { speaker: 'Elrond', text: "Greetings, traveler. What brings you to Rivendell?" },
      { speaker: 'Player', options: [
        { text: "I'm seeking knowledge about the One Ring.", next: 'ring-info' },
        { text: "Just passing through.", next: 'pass-through' }
      ]}
    ]);
  } else if (targetId === 'mystic-pond') {
    alert("You gaze into the mystical pond, feeling a strange energy.");
  }
}

// Start dialogue sequence
function startDialogue(lines) {
  gameState.inDialogue = true;
  showDialogue(lines);
}

// Show dialogue
function showDialogue(lines) {
  const dialogueBox = document.getElementById('dialogue-box');
  const dialogueText = document.getElementById('dialogue-text');
  const dialogueOptions = document.getElementById('dialogue-options');

  dialogueBox.classList.remove('hidden');

  // For simplicity, handle only one line or options at a time
  if (Array.isArray(lines)) {
    // Show first line
    const line = lines.shift();
    dialogueText.innerHTML = `<strong>${line.speaker}:</strong> ${line.text}`;
    // If options are present
    if (line.options) {
      dialogueOptions.innerHTML = '';
      line.options.forEach(opt => {
        const btn = document.createElement('button');
        btn.innerText = opt.text;
        btn.addEventListener('click', () => {
          // For simplicity, handle next steps based on choice
          if (opt.next === 'ring-info') {
            showDialogue([
              { speaker: 'Elrond', text: "The One Ring is a source of great power and danger." },
              { speaker: 'Player', text: "Thank you for the information." }
            ]);
          } else if (opt.next === 'pass-through') {
            showDialogue([
              { speaker: 'Elrond', text: "Very well. Safe travels." }
            ]);
          }
        });
        dialogueOptions.appendChild(btn);
      });
    } else {
      // No options, proceed to next line or close
      setTimeout(() => {
        dialogueBox.classList.add('hidden');
        gameState.inDialogue = false;
      }, 3000);
    }
  }
}

// Update quest indicator
function updateQuestIndicator() {
  const indicator = document.getElementById('quest-indicator');
  if (gameState.quests.length > 0) {
    indicator.innerText = `Quests: ${gameState.quests.join(', ')}`;
  } else {
    indicator.innerText = 'Quests: None';
  }
}

// Setup event listeners
function setupEventListeners() {
  // For future interactions, e.g., inventory clicks, combat buttons
  document.getElementById('attack-btn').addEventListener('click', () => {
    // Placeholder combat logic
    alert('You attack the enemy!');
  });
  document.getElementById('defend-btn').addEventListener('click', () => {
    alert('You defend against the attack!');
  });
  document.getElementById('use-item-btn').addEventListener('click', () => {
    alert('Use item feature coming soon.');
  });
}

// Save and load functions (simplified)
function saveGame() {
  localStorage.setItem('middleEarthSave', JSON.stringify(gameState));
}

function loadGame() {
  const saved = localStorage.getItem('middleEarthSave');
  if (saved) {
    Object.assign(gameState, JSON.parse(saved));
    renderLocation();
    updateQuestIndicator();
  }
}

// Initialize game on page load
window.onload = () => {
  initGame();
};