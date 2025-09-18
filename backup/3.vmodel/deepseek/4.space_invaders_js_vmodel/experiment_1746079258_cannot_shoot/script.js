// script.js
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreDisplay = document.getElementById('score');
    const livesDisplay = document.getElementById('lives');
    const levelDisplay = document.getElementById('level');
    const startBtn = document.getElementById('startBtn');
    const pauseBtn = document.getElementById('pauseBtn');
    const gameMessage = document.getElementById('gameMessage');

    // Game state
    const gameState = {
        START: 'start',
        PLAY: 'play',
        PAUSE: 'pause',
        GAME_OVER: 'game_over',
        LEVEL_TRANSITION: 'level_transition'
    };
    let currentState = gameState.START;
    let gameLoop;
    let lastTime = 0;
    let score = 0;
    let lives = 3;
    let level = 1;
    let gameSpeed = 1;

    // Player
    const player = {
        x: canvas.width / 2,
        y: canvas.height - 50,
        width: 50,
        height: 30,
        speed: 8,
        color: '#0f0',
        isShooting: false,
        lastShot: 0,
        cooldown: 500
    };

    // Bullets
    const bullets = [];
    const bulletConfig = {
        player: {
            speed: -10,
            width: 3,
            height: 15,
            color: '#0f0'
        },
        alien: {
            speed: 5,
            width: 3,
            height: 15,
            color: '#f00'
        }
    };

    // Aliens
    const alienConfig = {
        rows: 5,
        cols: 11,
        width: 40,
        height: 30,
        padding: 20,
        offsetTop: 100,
        offsetLeft: 100,
        speed: 1,
        direction: 1,
        moveDownDistance: 20,
        edgeMargin: 20,
        shootChance: 0.005
    };
    let aliens = [];
    let alienBullets = [];

    // UFO
    let ufo = {
        x: -100,
        y: 50,
        width: 60,
        height: 20,
        speed: 2,
        active: false,
        color: '#ff0'
    };
    let ufoSpawnTimer = 0;
    const ufoSpawnInterval = 10000;

    // Initialize game
    function initGame() {
        score = 0;
        lives = 3;
        level = 1;
        gameSpeed = 1;
        bullets.length = 0;
        alienBullets.length = 0;
        ufo.active = false;
        createAliens();
        updateUI();
        gameMessage.textContent = '';
    }

    function createAliens() {
        aliens = [];
        for (let row = 0; row < alienConfig.rows; row++) {
            for (let col = 0; col < alienConfig.cols; col++) {
                aliens.push({
                    x: col * (alienConfig.width + alienConfig.padding) + alienConfig.offsetLeft,
                    y: row * (alienConfig.height + alienConfig.padding) + alienConfig.offsetTop,
                    width: alienConfig.width,
                    height: alienConfig.height,
                    color: row < 1 ? '#f00' : row < 3 ? '#f90' : row < 5 ? '#0ff' : '#f0f',
                    points: (alienConfig.rows - row) * 10,
                    alive: true
                });
            }
        }
    }

    function updateUI() {
        scoreDisplay.textContent = score;
        livesDisplay.textContent = lives;
        levelDisplay.textContent = level;
    }

    function startGame() {
        if (currentState === gameState.START || currentState === gameState.GAME_OVER) {
            initGame();
        }
        currentState = gameState.PLAY;
        gameMessage.textContent = '';
        lastTime = performance.now();
        gameLoop = requestAnimationFrame(gameUpdate);
    }

    function pauseGame() {
        if (currentState === gameState.PLAY) {
            currentState = gameState.PAUSE;
            cancelAnimationFrame(gameLoop);
            gameMessage.textContent = 'PAUSED';
        } else if (currentState === gameState.PAUSE) {
            currentState = gameState.PLAY;
            lastTime = performance.now();
            gameLoop = requestAnimationFrame(gameUpdate);
            gameMessage.textContent = '';
        }
    }

    function gameOver() {
        currentState = gameState.GAME_OVER;
        cancelAnimationFrame(gameLoop);
        gameMessage.textContent = 'GAME OVER';
    }

    function nextLevel() {
        level++;
        gameSpeed *= 1.1;
        alienConfig.shootChance *= 1.2;
        currentState = gameState.LEVEL_TRANSITION;
        gameMessage.textContent = `LEVEL ${level}`;
        setTimeout(() => {
            createAliens();
            currentState = gameState.PLAY;
            gameMessage.textContent = '';
        }, 2000);
    }

    function gameUpdate(currentTime) {
        const deltaTime = currentTime - lastTime;
        lastTime = currentTime;

        if (currentState === gameState.PLAY) {
            update(deltaTime);
            checkCollisions();
            checkGameState();
        }

        draw();
        gameLoop = requestAnimationFrame(gameUpdate);
    }

    function update(deltaTime) {
        // Update player
        if (keys.ArrowLeft && player.x > 0) {
            player.x -= player.speed;
        }
        if (keys.ArrowRight && player.x < canvas.width - player.width) {
            player.x += player.speed;
        }

        // Player shooting
        if (keys.Space && currentTime - player.lastShot > player.cooldown) {
            shootPlayer();
            player.lastShot = currentTime;
        }

        // Update bullets
        for (let i = bullets.length - 1; i >= 0; i--) {
            bullets[i].y += bullets[i].speed;
            if (bullets[i].y < 0 || bullets[i].y > canvas.height) {
                bullets.splice(i, 1);
            }
        }

        // Update aliens
        let edgeReached = false;
        for (const alien of aliens) {
            if (alien.alive) {
                alien.x += alienConfig.speed * alienConfig.direction * gameSpeed;
                if ((alien.x <= alienConfig.edgeMargin && alienConfig.direction < 0) || 
                    (alien.x >= canvas.width - alien.width - alienConfig.edgeMargin && alienConfig.direction > 0)) {
                    edgeReached = true;
                }
            }
        }

        if (edgeReached) {
            alienConfig.direction *= -1;
            for (const alien of aliens) {
                if (alien.alive) {
                    alien.y += alienConfig.moveDownDistance;
                }
            }
        }

        // Alien shooting
        if (Math.random() < alienConfig.shootChance * gameSpeed) {
            const aliveAliens = aliens.filter(alien => alien.alive);
            if (aliveAliens.length > 0) {
                const shooter = aliveAliens[Math.floor(Math.random() * aliveAliens.length)];
                alienBullets.push({
                    x: shooter.x + shooter.width / 2 - bulletConfig.alien.width / 2,
                    y: shooter.y + shooter.height,
                    width: bulletConfig.alien.width,
                    height: bulletConfig.alien.height,
                    speed: bulletConfig.alien.speed * gameSpeed,
                    color: bulletConfig.alien.color
                });
            }
        }

        // Update alien bullets
        for (let i = alienBullets.length - 1; i >= 0; i--) {
            alienBullets[i].y += alienBullets[i].speed;
            if (alienBullets[i].y > canvas.height) {
                alienBullets.splice(i, 1);
            }
        }

        // UFO logic
        ufoSpawnTimer += deltaTime;
        if (!ufo.active && ufoSpawnTimer > ufoSpawnInterval) {
            ufo.active = true;
            ufo.x = -ufo.width;
            ufoSpawnTimer = 0;
        }

        if (ufo.active) {
            ufo.x += ufo.speed * gameSpeed;
            if (ufo.x > canvas.width) {
                ufo.active = false;
            }
        }
    }

    function shootPlayer() {
        bullets.push({
            x: player.x + player.width / 2 - bulletConfig.player.width / 2,
            y: player.y,
            width: bulletConfig.player.width,
            height: bulletConfig.player.height,
            speed: bulletConfig.player.speed,
            color: bulletConfig.player.color
        });
    }

    function checkCollisions() {
        // Player bullets with aliens
        for (let i = bullets.length - 1; i >= 0; i--) {
            for (let j = aliens.length - 1; j >= 0; j--) {
                if (aliens[j].alive && checkCollision(bullets[i], aliens[j])) {
                    aliens[j].alive = false;
                    bullets.splice(i, 1);
                    score += aliens[j].points;
                    updateUI();
                    break;
                }
            }
        }

        // Alien bullets with player
        for (let i = alienBullets.length - 1; i >= 0; i--) {
            if (checkCollision(alienBullets[i], player)) {
                alienBullets.splice(i, 1);
                lives--;
                updateUI();
                if (lives <= 0) {
                    gameOver();
                }
                break;
            }
        }

        // Aliens with player
        for (const alien of aliens) {
            if (alien.alive && checkCollision(alien, player)) {
                gameOver();
                break;
            }
        }

        // Player bullets with UFO
        if (ufo.active) {
            for (let i = bullets.length - 1; i >= 0; i--) {
                if (checkCollision(bullets[i], ufo)) {
                    bullets.splice(i, 1);
                    ufo.active = false;
                    score += 500;
                    updateUI();
                    break;
                }
            }
        }
    }

    function checkCollision(obj1, obj2) {
        return (
            obj1.x < obj2.x + obj2.width &&
            obj1.x + obj1.width > obj2.x &&
            obj1.y < obj2.y + obj2.height &&
            obj1.y + obj1.height > obj2.y
        );
    }

    function checkGameState() {
        // Check if all aliens are dead
        if (aliens.every(alien => !alien.alive)) {
            nextLevel();
        }

        // Check if aliens reached bottom
        for (const alien of aliens) {
            if (alien.alive && alien.y + alien.height >= player.y) {
                gameOver();
                break;
            }
        }
    }

    function draw() {
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Draw player
        ctx.fillStyle = player.color;
        ctx.fillRect(player.x, player.y, player.width, player.height);

        // Draw bullets
        for (const bullet of bullets) {
            ctx.fillStyle = bullet.color;
            ctx.fillRect(bullet.x, bullet.y, bullet.width, bullet.height);
        }

        // Draw aliens
        for (const alien of aliens) {
            if (alien.alive) {
                ctx.fillStyle = alien.color;
                ctx.fillRect(alien.x, alien.y, alien.width, alien.height);
            }
        }

        // Draw alien bullets
        for (const bullet of alienBullets) {
            ctx.fillStyle = bullet.color;
            ctx.fillRect(bullet.x, bullet.y, bullet.width, bullet.height);
        }

        // Draw UFO
        if (ufo.active) {
            ctx.fillStyle = ufo.color;
            ctx.fillRect(ufo.x, ufo.y, ufo.width, ufo.height);
        }
    }

    // Input handling
    const keys = {};
    document.addEventListener('keydown', (e) => {
        keys[e.key] = true;
    });
    document.addEventListener('keyup', (e) => {
        keys[e.key] = false;
    });

    // Button events
    startBtn.addEventListener('click', startGame);
    pauseBtn.addEventListener('click', pauseGame);

    // Initial draw
    draw();
});