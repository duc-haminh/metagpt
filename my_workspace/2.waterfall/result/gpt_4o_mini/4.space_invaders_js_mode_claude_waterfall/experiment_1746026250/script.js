// script.js
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
canvas.width = 480;
canvas.height = 640;

const gameContainer = document.getElementById('game-container');
const scoreDisplay = document.getElementById('scoreDisplay');
const livesIndicator = document.getElementById('livesIndicator');
const startScreen = document.getElementById('startScreen');
const gameOverScreen = document.getElementById('gameOverScreen');
const finalScoreDisplay = document.getElementById('finalScoreDisplay');
const playButton = document.getElementById('playButton');
const restartButton = document.getElementById('restartButton');

let gameManager;

class GameManager {
    constructor() {
        this.player = new Player();
        this.aliens = [];
        this.barriers = [];
        this.score = 0;
        this.lives = 3;
        this.state = 'start';
        this.alienSpeed = 1;
        this.alienDirection = 1;
        this.createAliens();
        this.createBarriers();
        this.bindEvents();
        this.update();
    }

    createAliens() {
        const rows = 5;
        const cols = 10;
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                this.aliens.push(new Alien(c * 40 + 30, r * 30 + 30));
            }
        }
    }

    createBarriers() {
        for (let i = 0; i < 3; i++) {
            this.barriers.push(new Barrier(i * 120 + 50, canvas.height - 100));
        }
    }

    bindEvents() {
        document.addEventListener('keydown', (e) => {
            if (this.state === 'play') {
                if (e.key === 'ArrowLeft' || e.key === 'a') {
                    this.player.moveLeft();
                } else if (e.key === 'ArrowRight' || e.key === 'd') {
                    this.player.moveRight();
                } else if (e.key === ' ') {
                    this.player.shoot();
                }
            }
        });

        playButton.addEventListener('click', () => this.startGame());
        restartButton.addEventListener('click', () => this.restartGame());
    }

    startGame() {
        this.state = 'play';
        startScreen.style.display = 'none';
        gameOverScreen.style.display = 'none';
        this.score = 0;
        this.lives = 3;
        this.updateUI();
        this.update();
    }

    restartGame() {
        this.state = 'start';
        this.aliens = [];
        this.player.reset();
        this.createAliens();
        this.createBarriers();
        this.startGame();
    }

    update() {
        if (this.state === 'play') {
            this.updateAliens();
            this.checkCollisions();
            this.render();
            requestAnimationFrame(() => this.update());
        }
    }

    updateAliens() {
        for (let alien of this.aliens) {
            alien.move(this.alienDirection);
        }
        if (this.aliens.length > 0) {
            const leftmost = Math.min(...this.aliens.map(a => a.x));
            const rightmost = Math.max(...this.aliens.map(a => a.x));
            if (leftmost <= 0 || rightmost >= canvas.width) {
                this.alienDirection *= -1;
                for (let alien of this.aliens) {
                    alien.y += 10;
                }
            }
        }
    }

    checkCollisions() {
        // Check for player shots hitting aliens
        this.player.bullets.forEach((bullet, bulletIndex) => {
            this.aliens.forEach((alien, alienIndex) => {
                if (bullet.y < alien.y + 20 && bullet.y > alien.y && bullet.x > alien.x && bullet.x < alien.x + 30) {
                    this.aliens.splice(alienIndex, 1);
                    this.player.bullets.splice(bulletIndex, 1);
                    this.score += 10;
                    this.updateUI();
                }
            });
        });

        // Check for aliens reaching the player
        this.aliens.forEach(alien => {
            if (alien.y + 20 >= canvas.height - 30) {
                this.lives = 0;
                this.gameOver();
            }
        });

        // Check for alien shots hitting player
        this.aliens.forEach(alien => {
            if (alien.shoot) {
                if (alien.shoot.y > canvas.height - 30 && alien.shoot.x > this.player.x && alien.shoot.x < this.player.x + 30) {
                    this.lives--;
                    alien.shoot = null; // Reset alien shot
                    this.updateUI();
                    if (this.lives <= 0) {
                        this.gameOver();
                    }
                }
            }
        });
    }

    gameOver() {
        this.state = 'game over';
        gameOverScreen.style.display = 'block';
        finalScoreDisplay.innerText = `Final Score: ${this.score}`;
    }

    updateUI() {
        scoreDisplay.innerText = `Score: ${this.score}`;
        livesIndicator.innerText = `Lives: ${this.lives}`;
    }

    render() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        this.player.render();
        this.aliens.forEach(alien => alien.render());
        this.barriers.forEach(barrier => barrier.render());
        this.player.bullets.forEach(bullet => bullet.render());
    }
}

class Player {
    constructor() {
        this.x = canvas.width / 2 - 15;
        this.y = canvas.height - 30;
        this.bullets = [];
    }

    moveLeft() {
        if (this.x > 0) this.x -= 5;
    }

    moveRight() {
        if (this.x < canvas.width - 30) this.x += 5;
    }

    shoot() {
        this.bullets.push(new Bullet(this.x + 15, this.y));
    }

    reset() {
        this.x = canvas.width / 2 - 15;
        this.bullets = [];
    }

    render() {
        ctx.fillStyle = 'white';
        ctx.fillRect(this.x, this.y, 30, 10);
        this.bullets.forEach(bullet => bullet.update());
    }
}

class Bullet {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.speed = 5;
    }

    update() {
        this.y -= this.speed;
        if (this.y < 0) {
            this.y = -10; // Remove bullet if it goes off screen
        }
    }

    render() {
        ctx.fillStyle = 'yellow';
        ctx.fillRect(this.x, this.y, 5, 10);
    }
}

class Alien {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.shoot = null;
    }

    move(direction) {
        this.x += direction * 1;
        if (Math.random() < 0.01) {
            this.shoot = new Bullet(this.x + 15, this.y + 20);
        }
    }

    render() {
        ctx.fillStyle = 'green';
        ctx.fillRect(this.x, this.y, 30, 20);
        if (this.shoot) {
            this.shoot.update();
            this.shoot.render();
        }
    }
}

class Barrier {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.width = 40;
        this.height = 20;
        this.health = 3; // Number of hits before destruction
    }

    render() {
        ctx.fillStyle = 'gray';
        ctx.fillRect(this.x, this.y, this.width, this.height);
    }

    destroy() {
        this.health--;
        if (this.health <= 0) {
            // Logic to remove barrier
        }
    }
}

window.onload = () => {
    gameManager = new GameManager();
};