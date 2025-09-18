// script.js
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

let paddleWidth = 10, paddleHeight = 100;
let player1Y = (canvas.height - paddleHeight) / 2;
let player2Y = (canvas.height - paddleHeight) / 2;
let ballX = canvas.width / 2, ballY = canvas.height / 2;
let ballRadius = 10;
let ballSpeedX = 5, ballSpeedY = 2;
let player1Score = 0, player2Score = 0;
let gameInterval;

document.getElementById('startButton').addEventListener('click', startGame);
document.getElementById('pauseButton').addEventListener('click', pauseGame);
document.getElementById('restartButton').addEventListener('click', restartGame);
document.addEventListener('keydown', handleKeyDown);
document.addEventListener('keyup', handleKeyUp);

function startGame() {
    if (!gameInterval) {
        gameInterval = setInterval(updateGame, 1000 / 60);
    }
}

function pauseGame() {
    clearInterval(gameInterval);
    gameInterval = null;
}

function restartGame() {
    player1Score = 0;
    player2Score = 0;
    ballX = canvas.width / 2;
    ballY = canvas.height / 2;
    ballSpeedX = 5;
    ballSpeedY = 2;
    updateScoreDisplay();
    startGame();
}

function handleKeyDown(event) {
    switch (event.key) {
        case 'ArrowUp':
            if (player2Y > 0) player2Y -= 10;
            break;
        case 'ArrowDown':
            if (player2Y < canvas.height - paddleHeight) player2Y += 10;
            break;
        case 'w':
            if (player1Y > 0) player1Y -= 10;
            break;
        case 's':
            if (player1Y < canvas.height - paddleHeight) player1Y += 10;
            break;
    }
}

function updateGame() {
    moveBall();
    draw();
}

function moveBall() {
    ballX += ballSpeedX;
    ballY += ballSpeedY;

    // Ball collision with top and bottom walls
    if (ballY + ballRadius > canvas.height || ballY - ballRadius < 0) {
        ballSpeedY = -ballSpeedY;
    }

    // Ball collision with paddles
    if (ballX - ballRadius < paddleWidth && ballY > player1Y && ballY < player1Y + paddleHeight) {
        ballSpeedX = -ballSpeedX;
    } else if (ballX + ballRadius > canvas.width - paddleWidth && ballY > player2Y && ballY < player2Y + paddleHeight) {
        ballSpeedX = -ballSpeedX;
    }

    // Ball out of bounds
    if (ballX - ballRadius < 0) {
        player2Score++;
        resetBall();
    } else if (ballX + ballRadius > canvas.width) {
        player1Score++;
        resetBall();
    }
}

function resetBall() {
    ballX = canvas.width / 2;
    ballY = canvas.height / 2;
    ballSpeedX = -ballSpeedX; // Change direction
    updateScoreDisplay();
}

function updateScoreDisplay() {
    document.getElementById('scoreDisplay').innerText = `Player 1: ${player1Score} | Player 2: ${player2Score}`;
}

function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'black';
    ctx.fillRect(0, player1Y, paddleWidth, paddleHeight);
    ctx.fillRect(canvas.width - paddleWidth, player2Y, paddleWidth, paddleHeight);
    ctx.beginPath();
    ctx.arc(ballX, ballY, ballRadius, 0, Math.PI * 2);
    ctx.fill();
}