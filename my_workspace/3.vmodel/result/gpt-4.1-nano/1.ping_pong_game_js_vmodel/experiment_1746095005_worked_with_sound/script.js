// script.js

// Main game script implementing the specified design

// =================== Constants and Globals ===================

const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const scoreLeftSpan = document.getElementById('scoreLeft');
const scoreRightSpan = document.getElementById('scoreRight');

const startBtn = document.getElementById('startBtn');
const pauseBtn = document.getElementById('pauseBtn');
const restartBtn = document.getElementById('restartBtn');

const GAME_WIDTH = canvas.width;
const GAME_HEIGHT = canvas.height;

// Game States
const GameStates = {
    Idle: 'Idle',
    Playing: 'Playing',
    Paused: 'Paused',
    GameOver: 'GameOver'
};

// =================== Data Structures ===================

class Paddle {
    constructor(x, y, width, height, speed) {
        this.position = { x: x, y: y };
        this.size = { width: width, height: height };
        this.speed = speed;
        this.movementDirection = 'none'; // 'up', 'down', 'none'
    }
}

class Ball {
    constructor(x, y, radius, speed, velocityX, velocityY) {
        this.position = { x: x, y: y };
        this.radius = radius;
        this.speed = speed;
        this.velocity = { x: velocityX, y: velocityY };
    }
}

class Score {
    constructor() {
        this.playerLeft = 0;
        this.playerRight = 0;
    }
}

class GameState {
    constructor() {
        this.state = GameStates.Idle;
        this.hitCount = 0;
        this.ballSpeed = 5;
    }
}

// =================== Initialize Components ===================

const paddleLeft = new Paddle(30, GAME_HEIGHT/2 - 50, 10, 100, 5);
const paddleRight = new Paddle(GAME_WIDTH - 40, GAME_HEIGHT/2 - 50, 10, 100, 5);

const ball = new Ball(GAME_WIDTH/2, GAME_HEIGHT/2, 10, 5, 4, 3);

const score = new Score();

const gameState = new GameState();

// Load sounds
const soundEffects = {
    hitSound: new Audio('https://actions.google.com/sounds/v1/alarms/beep_short.ogg'),
    scoreSound: new Audio('https://actions.google.com/sounds/v1/alarms/laser.ogg')
};

// For visual effects
let visualEffects = [];

// =================== User Input Handling ===================

const keysDown = {};

window.addEventListener('keydown', (e) => {
    userInput.onKeyDown(e);
});
window.addEventListener('keyup', (e) => {
    userInput.onKeyUp(e);
});

document.getElementById('startBtn').addEventListener('click', () => {
    gameControl.startGame();
});
document.getElementById('pauseBtn').addEventListener('click', () => {
    gameControl.pauseGame();
});
document.getElementById('restartBtn').addEventListener('click', () => {
    gameControl.restartGame();
});

// =================== Components ===================

const userInput = {
    onKeyDown: function(e) {
        keysDown[e.key] = true;
        // Paddle controls
        if (gameState.state === GameStates.Playing) {
            if (e.key === 'w' || e.key === 'W') {
                paddleLeft.movementDirection = 'up';
            } else if (e.key === 's' || e.key === 'S') {
                paddleLeft.movementDirection = 'down';
            } else if (e.key === 'ArrowUp') {
                paddleRight.movementDirection = 'up';
            } else if (e.key === 'ArrowDown') {
                paddleRight.movementDirection = 'down';
            }
        }
    },
    onKeyUp: function(e) {
        delete keysDown[e.key];
        // Stop paddle movement when key released
        if (e.key === 'w' || e.key === 'W') {
            if (paddleLeft.movementDirection === 'up') paddleLeft.movementDirection = 'none';
        } else if (e.key === 's' || e.key === 'S') {
            if (paddleLeft.movementDirection === 'down') paddleLeft.movementDirection = 'none';
        } else if (e.key === 'ArrowUp') {
            if (paddleRight.movementDirection === 'up') paddleRight.movementDirection = 'none';
        } else if (e.key === 'ArrowDown') {
            if (paddleRight.movementDirection === 'down') paddleRight.movementDirection = 'none';
        }
    }
};

const gameControl = {
    startGame: function() {
        if (gameState.state === GameStates.Idle || gameState.state === GameStates.GameOver) {
            resetGame();
            gameState.state = GameStates.Playing;
        } else if (gameState.state === GameStates.Paused) {
            gameState.state = GameStates.Playing;
        }
    },
    pauseGame: function() {
        if (gameState.state === GameStates.Playing) {
            gameState.state = GameStates.Paused;
        }
    },
    restartGame: function() {
        resetGame();
        gameState.state = GameStates.Idle;
        updateScoresDisplay();
    }
};

function resetGame() {
    // Reset positions
    paddleLeft.position.y = GAME_HEIGHT/2 - paddleLeft.size.height/2;
    paddleRight.position.y = GAME_HEIGHT/2 - paddleRight.size.height/2;
    ball.position.x = GAME_WIDTH/2;
    ball.position.y = GAME_HEIGHT/2;
    ball.velocity.x = (Math.random() > 0.5 ? 1 : -1) * ball.speed;
    ball.velocity.y = (Math.random() > 0.5 ? 1 : -1) * ball.speed;
    score.playerLeft = 0;
    score.playerRight = 0;
    gameState.hitCount = 0;
    gameState.ballSpeed = 5;
    updateScoresDisplay();
}

function updateScoresDisplay() {
    scoreLeftSpan.textContent = score.playerLeft;
    scoreRightSpan.textContent = score.playerRight;
}

// =================== Game Loop ===================

let lastTime = null;

function gameLoop(timestamp) {
    if (!lastTime) lastTime = timestamp;
    const deltaTime = (timestamp - lastTime) / 1000; // in seconds
    lastTime = timestamp;

    if (gameState.state === GameStates.Playing) {
        update(deltaTime);
        render();
    } else if (gameState.state === GameStates.Paused || gameState.state === GameStates.Idle || gameState.state === GameStates.GameOver) {
        render(); // Still render to show static state
    }

    requestAnimationFrame(gameLoop);
}

function update(deltaTime) {
    // Update paddles
    updatePaddle(paddleLeft, deltaTime);
    updatePaddle(paddleRight, deltaTime);

    // Update ball physics
    ballPhysicsUpdate(deltaTime);

    // Detect collisions
    collisionDetection();

    // Check for scoring
    scoreUpdate();

    // Update visual effects
    updateVisualEffects(deltaTime);
}

function updatePaddle(paddle, deltaTime) {
    if (paddle.movementDirection === 'up') {
        paddle.position.y -= paddle.speed;
    } else if (paddle.movementDirection === 'down') {
        paddle.position.y += paddle.speed;
    }
    // Keep within bounds
    if (paddle.position.y < 0) paddle.position.y = 0;
    if (paddle.position.y + paddle.size.height > GAME_HEIGHT) paddle.position.y = GAME_HEIGHT - paddle.size.height;
}

function ballPhysicsUpdate(deltaTime) {
    // Calculate new position
    ball.position.x += ball.velocity.x;
    ball.position.y += ball.velocity.y;

    // Check for top/bottom wall collision
    if (ball.position.y - ball.radius <= 0 || ball.position.y + ball.radius >= GAME_HEIGHT) {
        ball.velocity.y *= -1;
        createVisualEffect('wallHit', ball.position.x, ball.position.y);
        soundEffects.hitSound.play();
    }
}

function collisionDetection() {
    // Paddle collision detection
    if (checkBallPaddleCollision(paddleLeft)) {
        ball.velocity.x = Math.abs(ball.velocity.x); // move right
        gameState.hitCount++;
        createVisualEffect('paddleHit', ball.position.x, ball.position.y);
        soundEffects.hitSound.play();
        speedAdjustment();
    } else if (checkBallPaddleCollision(paddleRight)) {
        ball.velocity.x = -Math.abs(ball.velocity.x); // move left
        gameState.hitCount++;
        createVisualEffect('paddleHit', ball.position.x, ball.position.y);
        soundEffects.hitSound.play();
        speedAdjustment();
    }

    // Check if ball passes beyond paddles (score)
    if (ball.position.x - ball.radius < 0) {
        // Right player scores
        score.playerRight++;
        scoreUpdate();
        resetBall();
        soundEffects.scoreSound.play();
    } else if (ball.position.x + ball.radius > GAME_WIDTH) {
        // Left player scores
        score.playerLeft++;
        scoreUpdate();
        resetBall();
        soundEffects.scoreSound.play();
    }
}

function checkBallPaddleCollision(paddle) {
    // AABB collision detection
    const ballX = ball.position.x;
    const ballY = ball.position.y;
    const paddleX = paddle.position.x;
    const paddleY = paddle.position.y;
    const paddleW = paddle.size.width;
    const paddleH = paddle.size.height;

    if (
        ballX + ball.radius >= paddleX &&
        ballX - ball.radius <= paddleX + paddleW &&
        ballY + ball.radius >= paddleY &&
        ballY - ball.radius <= paddleY + paddleH
    ) {
        return true;
    }
    return false;
}

function resetBall() {
    ball.position.x = GAME_WIDTH/2;
    ball.position.y = GAME_HEIGHT/2;
    // Random initial direction
    const dirX = Math.random() > 0.5 ? 1 : -1;
    const dirY = Math.random() > 0.5 ? 1 : -1;
    ball.velocity.x = dirX * ball.speed;
    ball.velocity.y = dirY * ball.speed;
    gameState.hitCount = 0;
}

function scoreUpdate() {
    updateScoresDisplay();
    // Check for game over condition if needed
    // For simplicity, let's assume first to 10 wins
    if (score.playerLeft >= 10 || score.playerRight >= 10) {
        gameState.state = GameStates.GameOver;
        alert(`Game Over! ${score.playerLeft > score.playerRight ? 'Left Player Wins!' : 'Right Player Wins!'}`);
    }
}

function speedAdjustment() {
    if (gameState.hitCount >= 5) {
        // Increase ball speed
        gameState.ballSpeed += 1;
        ball.speed = gameState.ballSpeed;
        // Adjust velocity vector to match new speed while maintaining direction
        const dirX = Math.sign(ball.velocity.x);
        const dirY = Math.sign(ball.velocity.y);
        ball.velocity.x = dirX * ball.speed;
        ball.velocity.y = dirY * ball.speed;
        gameState.hitCount = 0;
    }
}

function createVisualEffect(type, x, y) {
    visualEffects.push({ type: type, x: x, y: y, duration: 0.2 });
}

function updateVisualEffects(deltaTime) {
    for (let i = visualEffects.length -1; i >=0; i--) {
        visualEffects[i].duration -= deltaTime;
        if (visualEffects[i].duration <= 0) {
            visualEffects.splice(i,1);
        }
    }
}

function render() {
    // Clear canvas
    ctx.clearRect(0, 0, GAME_WIDTH, GAME_HEIGHT);

    // Draw paddles
    drawPaddle(paddleLeft);
    drawPaddle(paddleRight);

    // Draw ball
    drawBall(ball);

    // Draw scores
    drawScores();

    // Draw visual effects
    drawVisualEffects();
}

function drawPaddle(paddle) {
    ctx.fillStyle = '#fff';
    ctx.fillRect(paddle.position.x, paddle.position.y, paddle.size.width, paddle.size.height);
}

function drawBall(ball) {
    ctx.fillStyle = '#ff0';
    ctx.beginPath();
    ctx.arc(ball.position.x, ball.position.y, ball.radius, 0, Math.PI*2);
    ctx.fill();
}

function drawScores() {
    ctx.fillStyle = '#fff';
    ctx.font = '24px Arial';
    ctx.fillText(score.playerLeft, 50, 50);
    ctx.fillText(score.playerRight, GAME_WIDTH - 70, 50);
}

function drawVisualEffects() {
    visualEffects.forEach(effect => {
        if (effect.type === 'paddleHit') {
            ctx.strokeStyle = 'cyan';
            ctx.lineWidth = 3;
            ctx.strokeRect(effect.x - 15, effect.y - 15, 30, 30);
        } else if (effect.type === 'wallHit') {
            ctx.strokeStyle = 'magenta';
            ctx.lineWidth = 3;
            ctx.strokeRect(effect.x - 20, effect.y - 20, 40, 40);
        }
    });
}

// =================== Start the game loop ===================

requestAnimationFrame(gameLoop);