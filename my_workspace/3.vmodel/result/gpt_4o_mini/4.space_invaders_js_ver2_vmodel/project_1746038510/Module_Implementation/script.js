class Vector2 {
    constructor(x, y) {
        this.x = x;
        this.y = y;
    }
}

class GameObject {
    constructor(position, size) {
        this.position = position;
        this.size = size;
        this.isActive = true;
    }
}

class PlayerModule extends GameObject {
    constructor() {
        super(new Vector2(250, 450), new Vector2(50, 20));
        this.lives = 3;
        this.score = 0;
    }

    moveLeft() {
        this.position.x -= 10;
    }

    moveRight() {
        this.position.x += 10;
    }

    shoot() {
        return new ProjectileModule(new Vector2(this.position.x + this.size.x / 2 - 2.5, this.position.y));
    }

    takeDamage() {
        this.lives--;
        if (this.lives <= 0) {
            endGame();
        }
    }
}

class EnemyModule extends GameObject {
    constructor(position) {
        super(position, new Vector2(40, 20));
        this.health = 1;
    }

    move() {
        this.position.x += this.direction;
        if (this.position.x <= 0 || this.position.x >= 500 - this.size.x) {
            this.direction *= -1;
            this.position.y += 20; // Move down
        }
    }

    attack() {
        // Attack logic can be implemented here
    }

    takeDamage() {
        this.health--;
        if (this.health <= 0) {
            this.isActive = false;
        }
    }
}

class ProjectileModule extends GameObject {
    constructor(position) {
        super(position, new Vector2(5, 5));
        this.speed = 2;
    }

    move() {
        this.position.y -= this.speed;
    }

    checkCollision(enemies) {
        for (let enemy of enemies) {
            if (enemy.isActive && this.position.x < enemy.position.x + enemy.size.x &&
                this.position.x + this.size.x > enemy.position.x &&
                this.position.y < enemy.position.y + enemy.size.y &&
                this.position.y + this.size.y > enemy.position.y) {
                enemy.takeDamage();
                this.isActive = false;
                return true;
            }
        }
        return false;
    }
}

let canvas = document.getElementById('gameCanvas');
let ctx = canvas.getContext('2d');
canvas.width = 500;
canvas.height = 500;

let player = new PlayerModule();
let enemies = [];
let projectiles = [];
let enemyDirection = 1;
let gameInterval;

function createEnemies() {
    for (let i = 0; i < 5; i++) {
        for (let j = 0; j < 3; j++) {
            enemies.push(new EnemyModule(new Vector2(i * 60 + 50, j * 40 + 30)));
        }
    }
}

function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'white';

    // Draw player
    ctx.fillRect(player.position.x, player.position.y, player.size.x, player.size.y);

    // Draw enemies
    for (let enemy of enemies) {
        if (enemy.isActive) {
            ctx.fillRect(enemy.position.x, enemy.position.y, enemy.size.x, enemy.size.y);
        }
    }

    // Draw projectiles
    for (let projectile of projectiles) {
        if (projectile.isActive) {
            ctx.fillRect(projectile.position.x, projectile.position.y, projectile.size.x, projectile.size.y);
        }
    }

    // Update score and lives
    document.getElementById('score').innerText = `Score: ${player.score}`;
    document.getElementById('lives').innerText = `Lives: ${player.lives}`;
}

function update() {
    for (let enemy of enemies) {
        enemy.move();
    }

    for (let projectile of projectiles) {
        projectile.move();
        if (projectile.position.y < 0) {
            projectile.isActive = false;
        }
        projectile.checkCollision(enemies);
    }

    projectiles = projectiles.filter(p => p.isActive);
    enemies = enemies.filter(e => e.isActive);
}

function endGame() {
    clearInterval(gameInterval);
    document.getElementById('game-over').classList.remove('hidden');
}

function gameLoop() {
    draw();
    update();
}

document.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft' && player.position.x > 0) {
        player.moveLeft();
    } else if (event.key === 'ArrowRight' && player.position.x < canvas.width - player.size.x) {
        player.moveRight();
    } else if (event.key === ' ') {
        projectiles.push(player.shoot());
    }
});

function startGame() {
    createEnemies();
    gameInterval = setInterval(gameLoop, 1000 / 60);
}

startGame();