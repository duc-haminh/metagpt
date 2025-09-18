// BallPhysicsModule
class Ball {
    constructor() {
        this.position = { x: 400, y: 200 };
        this.velocity = { vx: 5, vy: 3 };
        this.size = 10;
    }

    updatePosition() {
        this.position.x += this.velocity.vx;
        this.position.y += this.velocity.vy;
        this.checkCollision();
    }

    checkCollision() {
        // Check for wall collisions
        if (this.position.y <= 0 || this.position.y >= 400 - this.size) {
            this.changeDirection('wall');
        }
    }

    changeDirection(collisionType) {
        if (collisionType === 'wall') {
            this.velocity.vy = -this.velocity.vy;
        }
    }

    reset() {
        this.position = { x: 400, y: 200 };
        this.velocity = { vx: 5, vy: 3 };
    }
}

// PaddleControlModule
class Paddle {
    constructor(isLeft) {
        this.position = 200;
        this.size = { width: 10, height: 100 };
        this.color = '#FF0000';
        this.isLeft = isLeft;
    }

    moveUp() {
        if (this.position > 0) {
            this.position -= 10;
        }
    }

    moveDown() {
        if (this.position < 400 - this.size.height) {
            this.position += 10;
        }
    }

    followMouse(mouseY) {
        this.position = mouseY - this.size.height / 2;
        if (this.position < 0) this.position = 0;
        if (this.position > 400 - this.size.height) this.position = 400 - this.size.height;
    }
}

// ScoreTrackingModule
class Score {
    constructor() {
        this.player1Score = 0;
        this.player2Score = 0;
        this.winningScore = 11;
    }

    incrementScore(player) {
        if (player === 1) {
            this.player1Score++;
        } else {
            this.player2Score++;
        }
    }

    checkWinningCondition() {
        if (this.player1Score >= this.winningScore) {
            alert("Player 1 wins!");
            this.resetScores();
        } else if (this.player2Score >= this.winningScore) {
            alert("Player 2 wins!");
            this.resetScores();
        }
    }

    resetScores() {
        this.player1Score = 0;
        this.player2Score = 0;
    }
}

// GameStateManager
class GameState {
    constructor() {
        this.currentState = 'serve';
    }

    changeState(newState) {
        this.currentState = newState;
    }

    getCurrentState() {
        return this.currentState;
    }
}

// Game Initialization
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const ball = new Ball();
const paddle1 = new Paddle(true);
const paddle2 = new Paddle(false);
const score = new Score();
const gameState = new GameState();

function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw ball
    ctx.beginPath();
    ctx.arc(ball.position.x, ball.position.y, ball.size, 0, Math.PI * 2);
    ctx.fillStyle = '#FFFFFF';
    ctx.fill();
    ctx.closePath();

    // Draw paddles
    ctx.fillStyle = paddle1.color;
    ctx.fillRect(0, paddle1.position, paddle1.size.width, paddle1.size.height);
    ctx.fillStyle = paddle2.color;
    ctx.fillRect(canvas.width - paddle2.size.width, paddle2.position, paddle2.size.width, paddle2.size.height);

    // Update scores
    document.getElementById('player1Score').innerText = `Player 1: ${score.player1Score}`;
    document.getElementById('player2Score').innerText = `Player 2: ${score.player2Score}`;
}

function update() {
    ball.updatePosition();
    // Check for paddle collisions
    if (ball.position.x <= paddle1.size.width && ball.position.y > paddle1.position && ball.position.y < paddle1.position + paddle1.size.height) {
        ball.changeDirection('paddle');
        ball.velocity.vx = -ball.velocity.vx; // Change direction
    } else if (ball.position.x >= canvas.width - paddle2.size.width - ball.size && ball.position.y > paddle2.position && ball.position.y < paddle2.position + paddle2.size.height) {
        ball.changeDirection('paddle');
        ball.velocity.vx = -ball.velocity.vx; // Change direction
    }

    // Check for scoring
    if (ball.position.x < 0) {
        score.incrementScore(2);
        ball.reset();
    } else if (ball.position.x > canvas.width) {
        score.incrementScore(1);
        ball.reset();
    }

    score.checkWinningCondition();
}

function gameLoop() {
    draw();
    update();
    requestAnimationFrame(gameLoop);
}

// Paddle controls
document.addEventListener('keydown', (event) => {
    if (event.key === 'w') paddle1.moveUp();
    if (event.key === 's') paddle1.moveDown();
    if (event.key === 'ArrowUp') paddle2.moveUp();
    if (event.key === 'ArrowDown') paddle2.moveDown();
});

// Start the game loop
gameLoop();