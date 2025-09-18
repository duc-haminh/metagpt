// script.js
const COMPONENTS = {
    GameEngine: class {
        constructor() {
            this.lastTime = 0;
            this.accumulator = 0;
            this.STEP = 16;
            this.running = false;
            
            this.player = new COMPONENTS.PlayerShipController();
            this.aliens = new COMPONENTS.AlienFleetManager();
            this.bullets = new COMPONENTS.BulletManager();
            this.collisions = new COMPONENTS.CollisionSystem();
            this.score = new COMPONENTS.ScoreTracker();
            this.state = new COMPONENTS.GameStateController();
            this.level = new COMPONENTS.LevelManager();
        }

        start() {
            this.running = true;
            requestAnimationFrame((timestamp) => this.gameLoop(timestamp));
        }

        gameLoop(timestamp) {
            if (!this.running) return;

            if (!this.lastTime) this.lastTime = timestamp;
            let delta = timestamp - this.lastTime;
            this.lastTime = timestamp;
            this.accumulator += delta;

            while (this.accumulator >= this.STEP) {
                this.processInput();
                this.update(this.STEP);
                this.accumulator -= this.STEP;
            }

            this.render();
            requestAnimationFrame((timestamp) => this.gameLoop(timestamp));
        }

        processInput() {
            this.player.handleInput();
        }

        update(delta) {
            if (this.state.current !== 'PLAYING') return;
            
            this.player.update(delta);
            this.aliens.update(delta);
            this.bullets.update(delta);
            this.collisions.check();
            this.level.update();
        }

        render() {
            const ctx = document.getElementById('gameCanvas').getContext('2d');
            ctx.fillStyle = '#000';
            ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
            
            this.player.draw(ctx);
            this.aliens.draw(ctx);
            this.bullets.draw(ctx);
        }
    },

    PlayerShipController: class {
        constructor() {
            this.x = 400;
            this.y = 550;
            this.speed = 480;
            this.cooldown = 0;
            this.keys = {};
            
            window.addEventListener('keydown', e => this.keys[e.key] = true);
            window.addEventListener('keyup', e => delete this.keys[e.key]);
        }

        handleInput() {
            if (this.keys.ArrowLeft) this.x = Math.max(40, this.x - this.speed * (16/1000));
            if (this.keys.ArrowRight) this.x = Math.min(760, this.x + this.speed * (16/1000));
            
            if (this.keys.Space && this.cooldown <= 0) {
                this.fire();
                this.cooldown = 500;
            }
        }

        update(delta) {
            if (this.cooldown > 0) this.cooldown -= delta;
        }

        fire() {
            COMPONENTS.BulletManager.addProjectile('player', this.x, this.y, -1);
        }

        draw(ctx) {
            ctx.fillStyle = '#0f0';
            ctx.fillRect(this.x - 24, this.y - 12, 48, 24);
        }
    },

    AlienFleetManager: class {
        constructor() {
            this.aliens = [];
            this.direction = 1;
            this.speed = 100;
            this.lastMove = 0;
            this.rows = 5;
            this.cols = 11;
            
            this.createFleet();
        }

        createFleet() {
            for (let row = 0; row < this.rows; row++) {
                for (let col = 0; col < this.cols; col++) {
                    this.aliens.push({
                        x: 100 + col * 64,
                        y: 100 + row * 48,
                        type: row === 0 ? 'top' : row < 3 ? 'middle' : 'basic',
                        alive: true
                    });
                }
            }
        }

        update(delta) {
            this.lastMove += delta;
            if (this.lastMove >= 1000) {
                this.aliens.forEach(alien => {
                    alien.x += this.direction * this.speed * (delta / 1000);
                });
                
                if (this.aliens.some(a => a.x > 760 || a.x < 40)) {
                    this.direction *= -1;
                    this.aliens.forEach(alien => alien.y += 32);
                }
                
                this.lastMove = 0;
            }
            
            if (Math.random() < 0.01) this.alienShoot();
        }

        alienShoot() {
            const candidates = this.aliens.filter(a => a.alive);
            if (candidates.length === 0) return;
            const shooter = candidates[Math.floor(Math.random() * candidates.length)];
            COMPONENTS.BulletManager.addProjectile('alien', shooter.x, shooter.y, 1);
        }

        draw(ctx) {
            this.aliens.forEach(alien => {
                if (!alien.alive) return;
                ctx.fillStyle = '#0f0';
                ctx.fillRect(alien.x - 16, alien.y - 8, 32, 16);
            });
        }
    },

    BulletManager: class {
        constructor() {
            this.pools = {
                player: Array(32).fill().map(() => ({ active: false })),
                alien: Array(32).fill().map(() => ({ active: false }))
            };
        }

        static addProjectile(type, x, y, dir) {
            const pool = this.pools[type];
            const bullet = pool.find(b => !b.active);
            if (!bullet) return;
            
            bullet.x = x;
            bullet.y = y;
            bullet.dir = dir;
            bullet.speed = type === 'player' ? 900 : 600;
            bullet.active = true;
        }

        update(delta) {
            ['player', 'alien'].forEach(type => {
                this.pools[type].forEach(bullet => {
                    if (!bullet.active) return;
                    bullet.y += bullet.dir * bullet.speed * (delta / 1000);
                    
                    if (bullet.y < -32 || bullet.y > 632) bullet.active = false;
                });
            });
        }

        draw(ctx) {
            ['player', 'alien'].forEach(type => {
                this.pools[type].forEach(bullet => {
                    if (!bullet.active) return;
                    ctx.fillStyle = type === 'player' ? '#0f0' : '#f00';
                    ctx.fillRect(bullet.x - 4, bullet.y - 8, 8, 16);
                });
            });
        }
    },

    CollisionSystem: class {
        check() {
            // Player bullets vs aliens
            COMPONENTS.BulletManager.pools.player.forEach(bullet => {
                if (!bullet.active) return;
                COMPONENTS.AlienFleetManager.aliens.forEach(alien => {
                    if (!alien.alive) return;
                    if (this.checkAABB(bullet, alien)) {
                        bullet.active = false;
                        alien.alive = false;
                        COMPONENTS.ScoreTracker.addScore(
                            alien.type === 'basic' ? 50 :
                            alien.type === 'middle' ? 100 : 150
                        );
                    }
                });
            });

            // Alien bullets vs player
            COMPONENTS.BulletManager.pools.alien.forEach(bullet => {
                if (!bullet.active) return;
                const player = COMPONENTS.GameEngine.player;
                if (this.checkAABB(bullet, player)) {
                    bullet.active = false;
                    COMPONENTS.ScoreTracker.loseLife();
                }
            });
        }

        checkAABB(a, b) {
            return a.x - 4 < b.x + 16 &&
                   a.x + 4 > b.x - 16 &&
                   a.y - 8 < b.y + 8 &&
                   a.y + 8 > b.y - 8;
        }
    },

    ScoreTracker: class {
        static addScore(points) {
            const scoreElem = document.getElementById('score');
            let score = parseInt(scoreElem.textContent) + points;
            scoreElem.textContent = score;
        }

        static loseLife() {
            const livesElem = document.getElementById('lives');
            let lives = parseInt(livesElem.textContent) - 1;
            livesElem.textContent = lives;
            if (lives <= 0) COMPONENTS.GameStateController.gameOver();
        }
    },

    GameStateController: class {
        static gameOver() {
            document.querySelector('.game-over').classList.add('active');
            document.getElementById('final-score').textContent = 
                document.getElementById('score').textContent;
            COMPONENTS.GameEngine.running = false;
        }
    },

    LevelManager: class {
        update() {
            // Difficulty scaling logic
        }
    }
};

// Initialize game
document.addEventListener('DOMContentLoaded', () => {
    const game = new COMPONENTS.GameEngine();
    
    document.addEventListener('keydown', e => {
        if (e.key === 'Enter') game.start();
        if (e.key === 'Escape') game.running = !game.running;
    });
});