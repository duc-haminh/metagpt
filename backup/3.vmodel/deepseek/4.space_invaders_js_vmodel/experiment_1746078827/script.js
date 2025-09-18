// script.js
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreElement = document.getElementById('score');
    const livesElement = document.getElementById('lives');
    const levelElement = document.getElementById('level');
    const gameOverElement = document.getElementById('gameOver');
    const startScreenElement = document.getElementById('startScreen');
    const finalScoreElement = document.getElementById('finalScore');
    const restartButton = document.getElementById('restart');
    const startButton = document.getElementById('start');

    // Game settings
    const GAME_WIDTH = 800;
    const GAME_HEIGHT = 600;
    const PLAYER_WIDTH = 50;
    const PLAYER_HEIGHT = 30;
    const PLAYER_SPEED = 5;
    const BULLET_WIDTH = 3;
    const BULLET_HEIGHT = 10;
    const BULLET_SPEED = 7;
    const ALIEN_WIDTH = 40;
    const ALIEN_HEIGHT = 30;
    const ALIEN_ROWS = 5;
    const ALIEN_COLS = 11;
    const ALIEN_PADDING = 20;
    const ALIEN_SPEED = 0.5;
    const ALIEN_DROP = 20;
    const UFO_WIDTH = 60;
    const UFO_HEIGHT = 30;
    const UFO_SPEED = 2;
    const UFO_SPAWN_RATE = 0.005;

    // Game state
    let gameState = {
        score: 0,
        lives: 3,
        level: 1,
        gameOver: false,
        paused: false,
        gameStarted: false,
        player: {
            x: GAME_WIDTH / 2 - PLAYER_WIDTH / 2,
            y: GAME_HEIGHT - PLAYER_HEIGHT - 20,
            width: PLAYER_WIDTH,
            height: PLAYER_HEIGHT,
            speed: PLAYER_SPEED,
            bullets: [],
            lastShot: 0
        },
        aliens: [],
        alienDirection: 1,
        alienSpeed: ALIEN_SPEED,
        alienDrop: ALIEN_DROP,
        alienBullets: [],
        ufo: null,
        ufoSpawnTimer: 0,
        keys: {
            left: false,
            right: false,
            fire: false
        }
    };

    // Initialize game
    function init() {
        canvas.width = GAME_WIDTH;
        canvas.height = GAME_HEIGHT;
        createAliens();
        setupEventListeners();
        startScreenElement.style.display = 'flex';
        gameOverElement.style.display = 'none';
    }

    // Create aliens
    function createAliens() {
        gameState.aliens = [];
        for (let row = 0; row < ALIEN_ROWS; row++) {
            for (let col = 0; col < ALIEN_COLS; col++) {
                gameState.aliens.push({
                    x: col * (ALIEN_WIDTH + ALIEN_PADDING) + 50,
                    y: row * (ALIEN_HEIGHT + ALIEN_PADDING) + 50,
                    width: ALIEN_WIDTH,
                    height: ALIEN_HEIGHT,
                    points: (ALIEN_ROWS - row) * 10,
                    alive: true
                });
            }
        }
    }

    // Setup event listeners
    function setupEventListeners() {
        document.addEventListener('keydown', handleKeyDown);
        document.addEventListener('keyup', handleKeyUp);
        restartButton.addEventListener('click', resetGame);
        startButton.addEventListener('click', startGame);
    }

    // Handle key down
    function handleKeyDown(e) {
        if (!gameState.gameStarted || gameState.gameOver) return;
        
        if (e.key === 'ArrowLeft' || e.key === 'a') {
            gameState.keys.left = true;
        } else if (e.key === 'ArrowRight' || e.key === 'd') {
            gameState.keys.right = true;
        } else if (e.key === ' ' || e.key === 'w') {
            gameState.keys.fire = true;
        } else if (e.key === 'p') {
            gameState.paused = !gameState.paused;
        }
    }

    // Handle key up
    function handleKeyUp(e) {
        if (e.key === 'ArrowLeft' || e.key === 'a') {
            gameState.keys.left = false;
        } else if (e.key === 'ArrowRight' || e.key === 'd') {
            gameState.keys.right = false;
        } else if (e.key === ' ' || e.key === 'w') {
            gameState.keys.fire = false;
        }
    }

    // Start game
    function startGame() {
        gameState.gameStarted = true;
        gameState.gameOver = false;
        gameState.score = 0;
        gameState.lives = 3;
        gameState.level = 1;
        gameState.player.x = GAME_WIDTH / 2 - PLAYER_WIDTH / 2;
        gameState.player.y = GAME_HEIGHT - PLAYER_HEIGHT - 20;
        gameState.player.bullets = [];
        gameState.alienBullets = [];
        gameState.ufo = null;
        gameState.alienSpeed = ALIEN_SPEED;
        createAliens();
        startScreenElement.style.display = 'none';
        gameOverElement.style.display = 'none';
        updateUI();
        gameLoop();
    }

    // Reset game
    function resetGame() {
        startGame();
    }

    // Game loop
    function gameLoop() {
        if (gameState.gameOver || !gameState.gameStarted) return;
        if (gameState.paused) {
            requestAnimationFrame(gameLoop);
            return;
        }

        update();
        render();
        requestAnimationFrame(gameLoop);
    }

    // Update game state
    function update() {
        updatePlayer();
        updatePlayerBullets();
        updateAliens();
        updateAlienBullets();
        updateUFO();
        checkCollisions();
        checkGameOver();
        checkLevelComplete();
    }

    // Update player
    function updatePlayer() {
        if (gameState.keys.left && gameState.player.x > 0) {
            gameState.player.x -= gameState.player.speed;
        }
        if (gameState.keys.right && gameState.player.x < GAME_WIDTH - gameState.player.width) {
            gameState.player.x += gameState.player.speed;
        }
        if (gameState.keys.fire && Date.now() - gameState.player.lastShot > 500) {
            fireBullet();
            gameState.player.lastShot = Date.now();
        }
    }

    // Fire bullet
    function fireBullet() {
        gameState.player.bullets.push({
            x: gameState.player.x + gameState.player.width / 2 - BULLET_WIDTH / 2,
            y: gameState.player.y,
            width: BULLET_WIDTH,
            height: BULLET_HEIGHT,
            speed: -BULLET_SPEED
        });
    }

    // Update player bullets
    function updatePlayerBullets() {
        for (let i = gameState.player.bullets.length - 1; i >= 0; i--) {
            gameState.player.bullets[i].y += gameState.player.bullets[i].speed;
            if (gameState.player.bullets[i].y < 0) {
                gameState.player.bullets.splice(i, 1);
            }
        }
    }

    // Update aliens
    function updateAliens() {
        let hitEdge = false;
        for (let alien of gameState.aliens) {
            if (!alien.alive) continue;
            alien.x += gameState.alienDirection * gameState.alienSpeed;
            if (alien.x <= 0 || alien.x + alien.width >= GAME_WIDTH) {
                hitEdge = true;
            }
        }

        if (hitEdge) {
            gameState.alienDirection *= -1;
            for (let alien of gameState.aliens) {
                if (alien.alive) {
                    alien.y += gameState.alienDrop;
                }
            }
        }

        // Random alien shooting
        if (Math.random() < 0.01) {
            const aliveAliens = gameState.aliens.filter(alien => alien.alive);
            if (aliveAliens.length > 0) {
                const shooter = aliveAliens[Math.floor(Math.random() * aliveAliens.length)];
                gameState.alienBullets.push({
                    x: shooter.x + shooter.width / 2 - BULLET_WIDTH / 2,
                    y: shooter.y + shooter.height,
                    width: BULLET_WIDTH,
                    height: BULLET_HEIGHT,
                    speed: BULLET_SPEED
                });
            }
        }
    }

    // Update alien bullets
    function updateAlienBullets() {
        for (let i = gameState.alienBullets.length - 1; i >= 0; i--) {
            gameState.alienBullets[i].y += gameState.alienBullets[i].speed;
            if (gameState.alienBullets[i].y > GAME_HEIGHT) {
                gameState.alienBullets.splice(i, 1);
            }
        }
    }

    // Update UFO
    function updateUFO() {
        if (!gameState.ufo && Math.random() < UFO_SPAWN_RATE) {
            gameState.ufo = {
                x: -UFO_WIDTH,
                y: 30,
                width: UFO_WIDTH,
                height: UFO_HEIGHT,
                speed: UFO_SPEED,
                points: Math.floor(Math.random() * 251) + 50
            };
        }

        if (gameState.ufo) {
            gameState.ufo.x += gameState.ufo.speed;
            if (gameState.ufo.x > GAME_WIDTH) {
                gameState.ufo = null;
            }
        }
    }

    // Check collisions
    function checkCollisions() {
        // Player bullets with aliens
        for (let i = gameState.player.bullets.length - 1; i >= 0; i--) {
            const bullet = gameState.player.bullets[i];
            for (let j = gameState.aliens.length - 1; j >= 0; j--) {
                const alien = gameState.aliens[j];
                if (alien.alive && checkCollision(bullet, alien)) {
                    gameState.score += alien.points;
                    alien.alive = false;
                    gameState.player.bullets.splice(i, 1);
                    break;
                }
            }
        }

        // Player bullets with UFO
        if (gameState.ufo) {
            for (let i = gameState.player.bullets.length - 1; i >= 0; i--) {
                const bullet = gameState.player.bullets[i];
                if (checkCollision(bullet, gameState.ufo)) {
                    gameState.score += gameState.ufo.points;
                    gameState.ufo = null;
                    gameState.player.bullets.splice(i, 1);
                    break;
                }
            }
        }

        // Alien bullets with player
        for (let i = gameState.alienBullets.length - 1; i >= 0; i--) {
            const bullet = gameState.alienBullets[i];
            if (checkCollision(bullet, gameState.player)) {
                gameState.lives--;
                gameState.alienBullets.splice(i, 1);
                updateUI();
                if (gameState.lives <= 0) {
                    gameState.gameOver = true;
                }
                break;
            }
        }
    }

    // Check collision between two objects
    function checkCollision(obj1, obj2) {
        return obj1.x < obj2.x + obj2.width &&
               obj1.x + obj1.width > obj2.x &&
               obj1.y < obj2.y + obj2.height &&
               obj1.y + obj1.height > obj2.y;
    }

    // Check game over
    function checkGameOver() {
        for (let alien of gameState.aliens) {
            if (alien.alive && alien.y + alien.height >= gameState.player.y) {
                gameState.gameOver = true;
                break;
            }
        }

        if (gameState.gameOver) {
            gameOverElement.style.display = 'flex';
            finalScoreElement.textContent = gameState.score;
        }
    }

    // Check level complete
    function checkLevelComplete() {
        const aliveAliens = gameState.aliens.filter(alien => alien.alive);
        if (aliveAliens.length === 0) {
            gameState.level++;
            gameState.alienSpeed += 0.2;
            createAliens();
            updateUI();
        }
    }

    // Update UI
    function updateUI() {
        scoreElement.textContent = gameState.score;
        livesElement.textContent = gameState.lives;
        levelElement.textContent = gameState.level;
    }

    // Render game
    function render() {
        ctx.clearRect(0, 0, GAME_WIDTH, GAME_HEIGHT);
        
        // Draw player
        ctx.fillStyle = '#0f0';
        ctx.fillRect(gameState.player.x, gameState.player.y, gameState.player.width, gameState.player.height);
        
        // Draw player bullets
        ctx.fillStyle = '#0f0';
        for (let bullet of gameState.player.bullets) {
            ctx.fillRect(bullet.x, bullet.y, bullet.width, bullet.height);
        }
        
        // Draw aliens
        ctx.fillStyle = '#f00';
        for (let alien of gameState.aliens) {
            if (alien.alive) {
                ctx.fillRect(alien.x, alien.y, alien.width, alien.height);
            }
        }
        
        // Draw alien bullets
        ctx.fillStyle = '#f00';
        for (let bullet of gameState.alienBullets) {
            ctx.fillRect(bullet.x, bullet.y, bullet.width, bullet.height);
        }
        
        // Draw UFO
        if (gameState.ufo) {
            ctx.fillStyle = '#ff0';
            ctx.fillRect(gameState.ufo.x, gameState.ufx.y, gameState.ufo.width, gameState.ufo.height);
        }
    }

    // Initialize the game
    init();
});