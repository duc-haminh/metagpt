// script.js
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const score1Elem = document.getElementById('score1');
const score2Elem = document.getElementById('score2');

// Game state
let isPlaying = false;
let lastTime = 0;
const PADDLE_SPEED = 400;

// Game objects
const paddles = {
    player1: {
        x: 30,
        y: canvas.height/2 - 50,
        width: 10,
        height: 100,
        score: 0
    },
    player2: {
        x: canvas.width - 40,
        y: canvas.height/2 - 50,
        width: 10,
        height: 100,
        score: 0
    }
};

const ball = {
    x: canvas.width/2,
    y: canvas.height/2,
    radius: 7,
    speedX: 400,
    speedY: 400
};

// Input handling
const keys = {
    w: false,
    s: false,
    ArrowUp: false,
    ArrowDown: false
};

document.addEventListener('keydown', (e) => keys[e.key] = true);
document.addEventListener('keyup', (e) => keys[e.key] = false);

// Game controls
document.getElementById('startBtn').addEventListener('click', () => {
    if (!isPlaying) {
        isPlaying = true;
        requestAnimationFrame(gameLoop);
    }
});

document.getElementById('pauseBtn').addEventListener('click', () => isPlaying = false);
document.getElementById('resetBtn').addEventListener('click', resetGame);

function updatePaddles(deltaTime) {
    // Player 1 movement (W/S)
    if (keys.w && paddles.player1.y > 0) {
        paddles.player1.y -= PADDLE_SPEED * deltaTime;
    }
    if (keys.s && paddles.player1.y < canvas.height - paddles.player1.height) {
        paddles.player1.y += PADDLE_SPEED * deltaTime;
    }

    // Player 2 movement (Up/Down arrows)
    if (keys.ArrowUp && paddles.player2.y > 0) {
        paddles.player2.y -= PADDLE_SPEED * deltaTime;
    }
    if (keys.ArrowDown && paddles.player2.y < canvas.height - paddles.player2.height) {
        paddles.player2.y += PADDLE_SPEED * deltaTime;
    }
}

function checkCollisions() {
    // Ball-paddle collisions
    for (const player of ['player1', 'player2']) {
        const paddle = paddles[player];
        if (ball.x - ball.radius < paddle.x + paddle.width &&
            ball.x + ball.radius > paddle.x &&
            ball.y > paddle.y &&
            ball.y < paddle.y + paddle.height) {
            ball.speedX *= -1;
        }
    }

    // Wall collisions
    if (ball.y - ball.radius < 0 || ball.y + ball.radius > canvas.height) {
        ball.speedY *= -1;
    }
}

function updateGame(deltaTime) {
    // Ball movement
    ball.x += ball.speedX * deltaTime;
    ball.y += ball.speedY * deltaTime;

    // Score check
    if (ball.x < 0) {
        paddles.player2.score++;
        resetBall();
    }
    if (ball.x > canvas.width) {
        paddles.player1.score++;
        resetBall();
    }
}

function draw() {
    // Clear canvas
    ctx.fillStyle = 'black';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Draw paddles
    ctx.fillStyle = 'white';
    for (const player of Object.values(paddles)) {
        ctx.fillRect(player.x, player.y, player.width, player.height);
    }

    // Draw ball
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
    ctx.fillStyle = 'white';
    ctx.fill();
    ctx.closePath();

    // Update scores
    score1Elem.textContent = paddles.player1.score;
    score2Elem.textContent = paddles.player2.score;
}

function resetBall() {
    ball.x = canvas.width/2;
    ball.y = canvas.height/2;
    ball.speedX *= Math.random() > 0.5 ? 1 : -1;
}

function resetGame() {
    paddles.player1.score = 0;
    paddles.player2.score = 0;
    resetBall();
}

function gameLoop(timestamp) {
    if (!lastTime) lastTime = timestamp;
    const deltaTime = (timestamp - lastTime) / 1000;
    lastTime = timestamp;

    if (isPlaying) {
        updatePaddles(deltaTime);
        checkCollisions();
        updateGame(deltaTime);
        draw();
        requestAnimationFrame(gameLoop);
    }
}