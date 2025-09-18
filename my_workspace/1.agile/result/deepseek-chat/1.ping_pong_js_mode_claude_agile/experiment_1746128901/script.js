// script.js
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

// Game elements
const paddleWidth = 100;
const paddleHeight = 15;
const paddleOffset = 20;

// Player paddle
const playerPaddle = {
    x: canvas.width / 2 - paddleWidth / 2,
    y: canvas.height - paddleOffset - paddleHeight,
    width: paddleWidth,
    height: paddleHeight,
    speed: 8,
    dx: 0
};

// Computer paddle
const computerPaddle = {
    x: canvas.width / 2 - paddleWidth / 2,
    y: paddleOffset,
    width: paddleWidth,
    height: paddleHeight,
    speed: 5,
    dx: 0
};

// Ball
const ball = {
    x: canvas.width / 2,
    y: canvas.height / 2,
    radius: 8,
    speed: 4,
    dx: 4,
    dy: 4
};

// Draw paddles and ball
function drawPaddle(x, y, width, height) {
    ctx.fillStyle = '#fff';
    ctx.fillRect(x, y, width, height);
}

function drawBall(x, y, radius) {
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();
}

// Update game elements
function update() {
    // Move player paddle
    playerPaddle.x += playerPaddle.dx;
    
    // Boundary checking for player paddle
    if (playerPaddle.x < 0) {
        playerPaddle.x = 0;
    }
    if (playerPaddle.x + playerPaddle.width > canvas.width) {
        playerPaddle.x = canvas.width - playerPaddle.width;
    }
    
    // Simple AI for computer paddle
    if (computerPaddle.x + computerPaddle.width / 2 < ball.x) {
        computerPaddle.x += computerPaddle.speed;
    } else {
        computerPaddle.x -= computerPaddle.speed;
    }
    
    // Boundary checking for computer paddle
    if (computerPaddle.x < 0) {
        computerPaddle.x = 0;
    }
    if (computerPaddle.x + computerPaddle.width > canvas.width) {
        computerPaddle.x = canvas.width - computerPaddle.width;
    }
}

// Draw everything
function draw() {
    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw paddles and ball
    drawPaddle(playerPaddle.x, playerPaddle.y, playerPaddle.width, playerPaddle.height);
    drawPaddle(computerPaddle.x, computerPaddle.y, computerPaddle.width, computerPaddle.height);
    drawBall(ball.x, ball.y, ball.radius);
}

// Key controls
function keyDown(e) {
    if (e.key === 'Right' || e.key === 'ArrowRight') {
        playerPaddle.dx = playerPaddle.speed;
    } else if (e.key === 'Left' || e.key === 'ArrowLeft') {
        playerPaddle.dx = -playerPaddle.speed;
    }
}

function keyUp(e) {
    if (e.key === 'Right' || e.key === 'ArrowRight' || e.key === 'Left' || e.key === 'ArrowLeft') {
        playerPaddle.dx = 0;
    }
}

// Event listeners
document.addEventListener('keydown', keyDown);
document.addEventListener('keyup', keyUp);

// Game loop
function gameLoop() {
    update();
    draw();
    requestAnimationFrame(gameLoop);
}

// Start the game
gameLoop();