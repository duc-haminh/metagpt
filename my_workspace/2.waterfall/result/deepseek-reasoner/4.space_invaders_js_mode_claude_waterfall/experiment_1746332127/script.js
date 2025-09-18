// script.js
class GameManager {
    constructor() {
        this.canvas = document.getElementById('game-canvas');
        this.ctx = this.canvas.getContext('2d');
        this.stateManager = new StateManager();
        this.uiManager = new UIManager();
        this.soundManager = new SoundManager();
        this.player = new Player(this.canvas.width/2, this.canvas.height - 50);
        this.alienSwarm = new AlienSwarm();
        this.projectileManager = new ProjectileManager();
        this.barrierManager = new BarrierManager();
        this.collisionSystem = new CollisionSystem();
        this.lastTime = 0;
        this.score = 0;
        this.difficulty = 1;

        this.initEventListeners();
        this.stateManager.setState('START');
    }

    initEventListeners() {
        document.addEventListener('keydown', (e) => {
            if(this.stateManager.currentState === 'PLAY') {
                if(['ArrowLeft', 'a'].includes(e.key)) this.player.moveLeft();
                if(['ArrowRight', 'd'].includes(e.key)) this.player.moveRight();
                if(e.key === ' ') this.player.shoot(this.projectileManager);
            }
        });

        document.getElementById('start-btn').addEventListener('click', () => {
            this.startNewGame();
        });

        document.getElementById('retry-btn').addEventListener('click', () => {
            this.stateManager.setState('START');
        });
    }

    startNewGame() {
        this.score = 0;
        this.difficulty = 1;
        this.player.reset();
        this.alienSwarm.reset();
        this.projectileManager.reset();
        this.barrierManager.reset();
        this.stateManager.setState('PLAY');
        this.gameLoop(0);
    }

    gameLoop(timestamp) {
        if(this.stateManager.currentState !== 'PLAY') return;
        
        const deltaTime = timestamp - this.lastTime;
        this.lastTime = timestamp;

        // Update game state
        this.alienSwarm.update(deltaTime, this.projectileManager);
        this.projectileManager.update(deltaTime);
        this.collisionSystem.checkCollisions(this);
        
        // Check game over conditions
        if(this.player.lives <= 0) {
            this.stateManager.setState('GAME_OVER');
            return;
        }

        // Render
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.player.draw(this.ctx);
        this.alienSwarm.draw(this.ctx);
        this.projectileManager.draw(this.ctx);
        this.barrierManager.draw(this.ctx);
        
        requestAnimationFrame((ts) => this.gameLoop(ts));
    }
}

class Player {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.speed = 500;
        this.width = 40;
        this.height = 20;
        this.lives = 3;
        this.lastShot = 0;
    }

    moveLeft() { this.x = Math.max(this.width/2, this.x - 10); }
    moveRight() { this.x = Math.min(800 - this.width/2, this.x + 10); }

    shoot(projectileManager) {
        if(Date.now() - this.lastShot > 500) {
            projectileManager.addProjectile(this.x, this.y - 20, -10, 'player');
            this.lastShot = Date.now();
        }
    }

    takeDamage() {
        this.lives--;
        this.x = 400;
    }

    reset() {
        this.x = 400;
        this.lives = 3;
    }

    draw(ctx) {
        ctx.fillStyle = '#0f0';
        ctx.beginPath();
        ctx.moveTo(this.x - this.width/2, this.y);
        ctx.lineTo(this.x + this.width/2, this.y);
        ctx.lineTo(this.x, this.y - this.height);
        ctx.closePath();
        ctx.fill();
    }
}

class AlienSwarm {
    constructor() {
        this.rows = 5;
        this.cols = 11;
        this.aliens = [];
        this.direction = 1;
        this.speed = 50;
        this.dropHeight = 20;
        this.lastFire = 0;
        this.reset();
    }

    reset() {
        this.aliens = [];
        for(let y = 0; y < this.rows; y++) {
            const row = [];
            for(let x = 0; x < this.cols; x++) {
                row.push({
                    x: 100 + x * 60,
                    y: 100 + y * 40,
                    width: 30,
                    height: 20,
                    alive: true
                });
            }
            this.aliens.push(row);
        }
    }

    update(deltaTime, projectileManager) {
        // Movement
        let edgeHit = false;
        this.aliens.forEach(row => row.forEach(alien => {
            if(!alien.alive) return;
            alien.x += this.speed * this.direction * deltaTime / 1000;
            if(alien.x < 50 || alien.x > 750) edgeHit = true;
        }));

        if(edgeHit) {
            this.direction *= -1;
            this.aliens.forEach(row => row.forEach(alien => alien.y += this.dropHeight));
            this.speed *= 1.1;
        }

        // Firing
        if(Date.now() - this.lastFire > 2000) {
            const activeColumns = [];
            for(let c = 0; c < this.cols; c++) {
                for(let r = this.rows - 1; r >= 0; r--) {
                    if(this.aliens[r][c].alive) {
                        activeColumns.push(c);
                        break;
                    }
                }
            }
            const col = activeColumns[Math.floor(Math.random() * activeColumns.length)];
            const alien = this.aliens[this.rows-1][col];
            projectileManager.addProjectile(alien.x, alien.y + 20, 5, 'alien');
            this.lastFire = Date.now();
        }
    }

    draw(ctx) {
        this.aliens.forEach(row => row.forEach(alien => {
            if(!alien.alive) return;
            ctx.fillStyle = '#0f0';
            ctx.fillRect(alien.x - alien.width/2, alien.y - alien.height/2, alien.width, alien.height);
        }));
    }
}

class ProjectileManager {
    constructor() {
        this.projectiles = [];
    }

    addProjectile(x, y, speed, type) {
        this.projectiles.push({
            x, y,
            width: 4,
            height: 10,
            speed,
            type
        });
    }

    update(deltaTime) {
        this.projectiles = this.projectiles.filter(p => {
            p.y += p.speed * deltaTime / 1000 * 60;
            return p.y > 0 && p.y < 600;
        });
    }

    draw(ctx) {
        this.projectiles.forEach(p => {
            ctx.fillStyle = p.type === 'player' ? '#0f0' : '#f00';
            ctx.fillRect(p.x - p.width/2, p.y - p.height/2, p.width, p.height);
        });
    }

    reset() {
        this.projectiles = [];
    }
}

class BarrierManager {
    constructor() {
        this.barriers = [];
        this.reset();
    }

    reset() {
        this.barriers = [];
        for(let i = 0; i < 4; i++) {
            this.barriers.push({
                x: 100 + i * 200,
                y: 450,
                width: 80,
                height: 40,
                health: 100
            });
        }
    }

    draw(ctx) {
        this.barriers.forEach(barrier => {
            if(barrier.health <= 0) return;
            ctx.fillStyle = `hsl(120, 100%, ${barrier.health/2}%)`;
            ctx.fillRect(barrier.x - barrier.width/2, barrier.y - barrier.height/2, barrier.width, barrier.height);
        });
    }
}

class CollisionSystem {
    checkCollisions(game) {
        // Player projectiles vs aliens
        game.projectileManager.projectiles
            .filter(p => p.type === 'player')
            .forEach(projectile => {
                game.alienSwarm.aliens.forEach(row => row.forEach(alien => {
                    if(!alien.alive) return;
                    if(this.checkAABB(projectile, alien)) {
                        alien.alive = false;
                        projectile.y = -100;
                        game.score += 100;
                        game.difficulty *= 1.02;
                    }
                }));
            });

        // Alien projectiles vs player
        game.projectileManager.projectiles
            .filter(p => p.type === 'alien')
            .forEach(projectile => {
                if(this.checkAABB(projectile, game.player)) {
                    game.player.takeDamage();
                    projectile.y = 1000;
                }
            });

        // Projectiles vs barriers
        game.projectileManager.projectiles.forEach(projectile => {
            game.barrierManager.barriers.forEach(barrier => {
                if(barrier.health <= 0) return;
                if(this.checkAABB(projectile, barrier)) {
                    barrier.health -= 20;
                    projectile.y = 1000;
                }
            });
        });
    }

    checkAABB(a, b) {
        return a.x - a.width/2 < b.x + b.width/2 &&
               a.x + a.width/2 > b.x - b.width/2 &&
               a.y - a.height/2 < b.y + b.height/2 &&
               a.y + a.height/2 > b.y - b.height/2;
    }
}

class UIManager {
    constructor() {
        this.scoreElement = document.getElementById('score');
        this.livesElement = document.getElementById('lives');
        this.startScreen = document.getElementById('start-screen');
        this.gameOverScreen = document.getElementById('game-over-screen');
    }

    updateHUD(score, lives) {
        this.scoreElement.textContent = score;
        this.livesElement.textContent = lives;
    }

    showScreen(state) {
        document.querySelectorAll('.screen').forEach(s => s.classList.remove('visible'));
        if(state === 'START') this.startScreen.classList.add('visible');
        if(state === 'GAME_OVER') {
            document.getElementById('final-score').textContent = `SCORE: ${game.score}`;
            this.gameOverScreen.classList.add('visible');
        }
    }
}

class StateManager {
    constructor() {
        this.currentState = 'START';
    }

    setState(newState) {
        this.currentState = newState;
        game.uiManager.showScreen(newState);
        if(newState === 'PLAY') game.uiManager.updateHUD(0, 3);
    }
}

class SoundManager {
    constructor() {
        this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
        this.sounds = {
            shoot: this.createSound(523.25),
            hit: this.createSound(349.23),
        };
    }

    createSound(frequency) {
        return () => {
            const osc = this.audioContext.createOscillator();
            const gain = this.audioContext.createGain();
            osc.connect(gain);
            gain.connect(this.audioContext.destination);
            osc.frequency.value = frequency;
            gain.gain.value = 0.1;
            osc.start();
            osc.stop(this.audioContext.currentTime + 0.1);
        };
    }

    playSound(name) {
        this.sounds[name]?.();
    }
}

// Initialize game
const game = new GameManager();