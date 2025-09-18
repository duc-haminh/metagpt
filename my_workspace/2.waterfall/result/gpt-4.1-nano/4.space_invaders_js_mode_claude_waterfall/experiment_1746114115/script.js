// script.js

// Constants for game
const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT = 600;

const PLAYER_WIDTH = 40;
const PLAYER_HEIGHT = 20;
const PLAYER_SPEED = 5;

const ALIEN_ROWS = 5;
const ALIEN_COLUMNS = 11;
const ALIEN_WIDTH = 40;
const ALIEN_HEIGHT = 30;
const ALIEN_HORIZONTAL_PADDING = 10;
const ALIEN_VERTICAL_PADDING = 10;
const ALIEN_START_X = 50;
const ALIEN_START_Y = 50;
const ALIEN_SPEED_START = 1;
const ALIEN_DESCEND_AMOUNT = 10;

const BARRIER_COUNT = 4;
const BARRIER_WIDTH = 60;
const BARRIER_HEIGHT = 40;
const BARRIER_Y_OFFSET = 400;

const PROJECTILE_WIDTH = 4;
const PROJECTILE_HEIGHT = 10;
const PLAYER_PROJECTILE_SPEED = -7;
const ALIEN_PROJECTILE_SPEED = 4;

const MAX_LIVES = 3;

// Game State
let gameState = 'start'; // 'start', 'playing', 'gameover'

// Canvas and context
const canvas = document.getElementById('gameCanvas');
canvas.width = CANVAS_WIDTH;
canvas.height = CANVAS_HEIGHT;
const ctx = canvas.getContext('2d');

// UI Elements
const startScreen = document.getElementById('startScreen');
const gameOverScreen = document.getElementById('gameOverScreen');
const finalScoreText = document.getElementById('finalScore');
const scoreDisplay = document.getElementById('scoreDisplay');
const livesDisplay = document.getElementById('livesDisplay');

const startButton = document.getElementById('startButton');
const restartButton = document.getElementById('restartButton');

const shootSound = document.getElementById('shootSound');
const explosionSound = document.getElementById('explosionSound');

// Game variables
let player;
let aliens = [];
let barriers = [];
let projectiles = [];
let alienProjectiles = [];
let score = 0;
let lives = MAX_LIVES;
let level = 1;
let alienSpeed = ALIEN_SPEED_START;
let alienDirection = 1; // 1: right, -1: left
let gameLoopInterval;
let keysPressed = {};

// Classes
class Player {
    constructor() {
        this.width = PLAYER_WIDTH;
        this.height = PLAYER_HEIGHT;
        this.x = (CANVAS_WIDTH - this.width) / 2;
        this.y = CANVAS_HEIGHT - this.height - 10;
        this.speed = PLAYER_SPEED;
        this.canShoot = true;
        this.shootCooldown = 500; // milliseconds
        this.lastShotTime = 0;
    }

    moveLeft() {
        this.x = Math.max(0, this.x - this.speed);
    }

    moveRight() {
        this.x = Math.min(CANVAS_WIDTH - this.width, this.x + this.speed);
    }

    shoot() {
        const now = Date.now();
        if (now - this.lastShotTime > this.shootCooldown) {
            projectiles.push(new Projectile(this.x + this.width/2, this.y, 0, PLAYER_PROJECTILE_SPEED));
            this.lastShotTime = now;
            shootSound.currentTime = 0;
            shootSound.play();
        }
    }

    draw() {
        ctx.fillStyle = 'white';
        ctx.fillRect(this.x, this.y, this.width, this.height);
    }
}

class Alien {
    constructor(x, y) {
        this.width = ALIEN_WIDTH;
        this.height = ALIEN_HEIGHT;
        this.x = x;
        this.y = y;
        this.alive = true;
        this.canFire = true;
        this.fireProbability = 0.001; // chance to fire each frame
    }

    move(dx, dy) {
        this.x += dx;
        this.y += dy;
    }

    draw() {
        if (this.alive) {
            ctx.fillStyle = 'green';
            ctx.fillRect(this.x, this.y, this.width, this.height);
        }
    }

    tryFire() {
        if (this.alive && Math.random() < this.fireProbability) {
            alienProjectiles.push(new Projectile(this.x + this.width/2, this.y + this.height, 0, ALIEN_PROJECTILE_SPEED));
        }
    }
}

class Barrier {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.width = BARRIER_WIDTH;
        this.height = BARRIER_HEIGHT;
        this.health = 3; // can be destroyed after 3 hits
    }

    draw() {
        ctx.fillStyle = 'gray';
        ctx.fillRect(this.x, this.y, this.width, this.height);
        // Optional: add visual damage indication based on health
        ctx.fillStyle = 'darkgray';
        if (this.health < 3) {
            ctx.fillRect(this.x + 5, this.y + 5, this.width - 10, this.height - 10);
        }
    }

    hit() {
        this.health -= 1;
        if (this.health <= 0) {
            // Remove barrier
            const index = barriers.indexOf(this);
            if (index > -1) {
                barriers.splice(index, 1);
            }
        }
    }
}

class Projectile {
    constructor(x, y, vx, vy) {
        this.x = x;
        this.y = y;
        this.vx = vx;
        this.vy = vy;
        this.width = PROJECTILE_WIDTH;
        this.height = PROJECTILE_HEIGHT;
        this.active = true;
    }

    update() {
        this.x += this.vx;
        this.y += this.vy;
        // Deactivate if out of bounds
        if (this.y < 0 || this.y > CANVAS_HEIGHT) {
            this.active = false;
        }
    }

    draw() {
        ctx.fillStyle = 'yellow';
        ctx.fillRect(this.x - this.width/2, this.y, this.width, this.height);
    }
}

// Initialize game
function initGame() {
    player = new Player();
    aliens = [];
    barriers = [];
    projectiles = [];
    alienProjectiles = [];
    score = 0;
    lives = MAX_LIVES;
    level = 1;
    alienSpeed = ALIEN_SPEED_START;
    alienDirection = 1;
    createAliens();
    createBarriers();
    updateUI();
}

// Create aliens formation
function createAliens() {
    for (let row = 0; row < ALIEN_ROWS; row++) {
        for (let col = 0; col < ALIEN_COLUMNS; col++) {
            const x = ALIEN_START_X + col * (ALIEN_WIDTH + ALIEN_HORIZONTAL_PADDING);
            const y = ALIEN_START_Y + row * (ALIEN_HEIGHT + ALIEN_VERTICAL_PADDING);
            aliens.push(new Alien(x, y));
        }
    }
}

// Create barriers
function createBarriers() {
    const spacing = (CANVAS_WIDTH - (BARRIER_COUNT * BARRIER_WIDTH)) / (BARRIER_COUNT + 1);
    for (let i = 0; i < BARRIER_COUNT; i++) {
        const x = spacing + i * (BARRIER_WIDTH + spacing);
        const y = BARRIER_Y_OFFSET;
        barriers.push(new Barrier(x, y));
    }
}

// Update UI
function updateUI() {
    scoreDisplay.textContent = `Score: ${score}`;
    livesDisplay.textContent = `Lives: ${lives}`;
}

// Game Loop
function gameLoop() {
    // Clear canvas
    ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

    // Draw background
    ctx.fillStyle = 'black';
    ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

    // Update and draw player
    if (gameState === 'playing') {
        if (keysPressed['ArrowLeft'] || keysPressed['a']) {
            player.moveLeft();
        }
        if (keysPressed['ArrowRight'] || keysPressed['d']) {
            player.moveRight();
        }
        if (keysPressed[' '] || keysPressed['Space']) {
            player.shoot();
        }
        player.draw();

        // Update aliens
        moveAliens();
        aliens.forEach(alien => {
            if (alien.alive) {
                alien.tryFire();
            }
        });

        // Update projectiles
        projectiles.forEach(p => p.update());
        alienProjectiles.forEach(p => p.update());

        // Remove inactive projectiles
        projectiles = projectiles.filter(p => p.active);
        alienProjectiles = alienProjectiles.filter(p => p.active);

        // Draw projectiles
        projectiles.forEach(p => p.draw());
        alienProjectiles.forEach(p => p.draw());

        // Draw aliens
        aliens.forEach(alien => alien.draw());

        // Draw barriers
        barriers.forEach(barrier => barrier.draw());

        // Handle collisions
        handleCollisions();

        // Check game over conditions
        checkGameOver();

        // Check level completion
        checkLevelComplete();
    }

    // Draw UI overlays
    if (gameState === 'start') {
        startScreen.style.display = 'flex';
    } else {
        startScreen.style.display = 'none';
    }

    if (gameState === 'gameover') {
        gameOverScreen.style.display = 'flex';
    } else {
        gameOverScreen.style.display = 'none';
    }

    // Request next frame
    requestAnimationFrame(gameLoop);
}

// Move aliens
function moveAliens() {
    let shouldChangeDirection = false;
    // Determine if aliens hit edge
    for (let alien of aliens) {
        if (alien.alive) {
            if (alien.x + alien.width >= CANVAS_WIDTH - 10 && alienDirection === 1) {
                shouldChangeDirection = true;
                break;
            } else if (alien.x <= 10 && alienDirection === -1) {
                shouldChangeDirection = true;
                break;
            }
        }
    }
    // Change direction if needed
    if (shouldChangeDirection) {
        alienDirection *= -1;
        // Move aliens down
        aliens.forEach(alien => {
            if (alien.alive) {
                alien.move(0, ALIEN_DESCEND_AMOUNT);
            }
        });
    } else {
        // Move aliens horizontally
        aliens.forEach(alien => {
            if (alien.alive) {
                alien.move(alienSpeed * alienDirection, 0);
            }
        });
    }
}

// Handle collisions
function handleCollisions() {
    // Player projectiles vs aliens
    projectiles.forEach(p => {
        if (p.active) {
            aliens.forEach(alien => {
                if (alien.alive && rectIntersect(p, alien)) {
                    alien.alive = false;
                    p.active = false;
                    score += 10;
                    explosionSound.currentTime = 0;
                    explosionSound.play();
                }
            });
        }
    });

    // Alien projectiles vs player
    alienProjectiles.forEach(p => {
        if (p.active && rectIntersect(p, player)) {
            p.active = false;
            loseLife();
        }
    });

    // Projectiles vs barriers
    projectiles.forEach(p => {
        if (p.active) {
            barriers.forEach(barrier => {
                if (rectIntersect(p, barrier)) {
                    p.active = false;
                    barrier.hit();
                }
            });
        }
    });
    alienProjectiles.forEach(p => {
        if (p.active) {
            barriers.forEach(barrier => {
                if (rectIntersect(p, barrier)) {
                    p.active = false;
                    barrier.hit();
                }
            });
        }
    });

    // Aliens reaching bottom or hitting player
    for (let alien of aliens) {
        if (alien.alive && alien.y + alien.height >= player.y) {
            // Alien reached player level
            loseLife();
            break;
        }
    }
}

// Check for game over
function checkGameOver() {
    if (lives <= 0) {
        gameOver();
    }
    // Check if aliens reached bottom
    for (let alien of aliens) {
        if (alien.alive && alien.y + alien.height >= CANVAS_HEIGHT - 50) {
            gameOver();
            break;
        }
    }
}

// Check level completion
function checkLevelComplete() {
    const remainingAliens = aliens.filter(alien => alien.alive);
    if (remainingAliens.length === 0) {
        // Next level
        level += 1;
        alienSpeed += 0.5; // increase speed
        createAliens();
    }
}

// Lose a life
function loseLife() {
    lives -= 1;
    updateUI();
    if (lives <= 0) {
        gameOver();
    } else {
        // Reset player position
        player.x = (CANVAS_WIDTH - player.width) / 2;
    }
}

// Game over
function gameOver() {
    gameState = 'gameover';
    document.getElementById('finalScore').textContent = `Final Score: ${score}`;
}

// Event listeners
document.addEventListener('keydown', (e) => {
    keysPressed[e.key] = true;
});
document.addEventListener('keyup', (e) => {
    keysPressed[e.key] = false;
});

// Button handlers
document.getElementById('startButton').addEventListener('click', () => {
    startGame();
});
document.getElementById('restartButton').addEventListener('click', () => {
    startGame();
});

// Start game
function startGame() {
    initGame();
    gameState = 'playing';
    startScreen.style.display = 'none';
    gameOverScreen.style.display = 'none';
    requestAnimationFrame(gameLoop);
}

// Utility: rectangle intersection
function rectIntersect(a, b) {
    return (
        a.x < b.x + b.width &&
        a.x + a.width > b.x &&
        a.y < b.y + b.height &&
        a.y + a.height > b.y
    );
}

// Initialize game on load
window.onload = () => {
    // Show start screen
    startScreen.style.display = 'flex';
};