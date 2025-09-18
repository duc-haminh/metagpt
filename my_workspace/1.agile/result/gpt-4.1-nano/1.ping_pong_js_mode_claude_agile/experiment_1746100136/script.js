// script.js

// Basic game setup and paddle movement implementation

// Get canvas and context
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

// Set canvas size
const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT = 600;
canvas.width = CANVAS_WIDTH;
canvas.height = CANVAS_HEIGHT;

// Game variables
let gameRunning = false;
let gamePaused = false;

// Paddles
const paddleWidth = 10;
const paddleHeight = 100;
const paddleSpeed = 5;

const leftPaddle = {
  x: 10,
  y: CANVAS_HEIGHT / 2 - paddleHeight / 2,
  width: paddleWidth,
  height: paddleHeight,
  dy: 0
};

const rightPaddle = {
  x: CANVAS_WIDTH - paddleWidth - 10,
  y: CANVAS_HEIGHT / 2 - paddleHeight / 2,
  width: paddleWidth,
  height: paddleHeight,
  dy: 0
};

// Ball
const ballRadius = 10;
const ball = {
  x: CANVAS_WIDTH / 2,
  y: CANVAS_HEIGHT / 2,
  dx: 4,
  dy: 4,
  radius: ballRadius
};

// Scores
let playerScore = 0;
let computerScore = 0;

// UI elements
const playerScoreElem = document.getElementById('playerScore');
const computerScoreElem = document.getElementById('computerScore');

const startBtn = document.getElementById('startBtn');
const pauseBtn = document.getElementById('pauseBtn');
const resetBtn = document.getElementById('resetBtn');

// Event listeners for control buttons
startBtn.addEventListener('click', () => {
  if (!gameRunning) {
    startGame();
  }
});
pauseBtn.addEventListener('click', () => {
  if (gameRunning) {
    togglePause();
  }
});
resetBtn.addEventListener('click', () => {
  resetGame();
});

// Keyboard controls for left paddle
const keys = {};

window.addEventListener('keydown', (e) => {
  keys[e.key] = true;
});

window.addEventListener('keyup', (e) => {
  keys[e.key] = false;
});

// Touch controls for mobile (optional, basic implementation)
canvas.addEventListener('touchstart', handleTouch);
canvas.addEventListener('touchmove', handleTouch);

function handleTouch(e) {
  e.preventDefault();
  const touchY = e.touches[0].clientY - canvas.getBoundingClientRect().top;
  // Move left paddle towards touch position
  if (touchY < leftPaddle.y + leftPaddle.height / 2) {
    leftPaddle.dy = -paddleSpeed;
  } else if (touchY > leftPaddle.y + leftPaddle.height / 2) {
    leftPaddle.dy = paddleSpeed;
  }
}

// Game control functions
function startGame() {
  gameRunning = true;
  gamePaused = false;
  requestAnimationFrame(gameLoop);
}

function togglePause() {
  gamePaused = !gamePaused;
  if (!gamePaused) {
    requestAnimationFrame(gameLoop);
  }
}

function resetGame() {
  // Reset positions
  leftPaddle.y = CANVAS_HEIGHT / 2 - paddleHeight / 2;
  rightPaddle.y = CANVAS_HEIGHT / 2 - paddleHeight / 2;
  ball.x = CANVAS_WIDTH / 2;
  ball.y = CANVAS_HEIGHT / 2;
  ball.dx = 4 * (Math.random() > 0.5 ? 1 : -1);
  ball.dy = 4 * (Math.random() > 0.5 ? 1 : -1);
  // Reset scores
  playerScore = 0;
  computerScore = 0;
  updateScores();
  gameRunning = false;
  gamePaused = false;
  clearCanvas();
}

// Update scores display
function updateScores() {
  playerScoreElem.textContent = playerScore;
  computerScoreElem.textContent = computerScore;
}

// Clear canvas
function clearCanvas() {
  ctx.fillStyle = 'black';
  ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
}

// Draw functions
function drawPaddle(paddle) {
  ctx.fillStyle = 'white';
  ctx.fillRect(paddle.x, paddle.y, paddle.width, paddle.height);
}

function drawBall() {
  ctx.beginPath();
  ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
  ctx.fillStyle = 'white';
  ctx.fill();
  ctx.closePath();
}

// Main game loop
function gameLoop() {
  if (!gameRunning || gamePaused) return;

  update();
  draw();

  requestAnimationFrame(gameLoop);
}

// Update game state
function update() {
  // Update paddles based on input
  if (keys['ArrowUp']) {
    rightPaddle.dy = -paddleSpeed;
  } else if (keys['ArrowDown']) {
    rightPaddle.dy = paddleSpeed;
  } else {
    rightPaddle.dy = 0;
  }

  if (keys['w'] || keys['W']) {
    leftPaddle.dy = -paddleSpeed;
  } else if (keys['s'] || keys['S']) {
    leftPaddle.dy = paddleSpeed;
  } else {
    leftPaddle.dy = 0;
  }

  // Move paddles
  leftPaddle.y += leftPaddle.dy;
  rightPaddle.y += rightPaddle.dy;

  // Keep paddles within bounds
  leftPaddle.y = Math.max(0, Math.min(CANVAS_HEIGHT - leftPaddle.height, leftPaddle.y));
  rightPaddle.y = Math.max(0, Math.min(CANVAS_HEIGHT - rightPaddle.height, rightPaddle.y));

  // Move ball
  ball.x += ball.dx;
  ball.y += ball.dy;

  // Wall collision (top and bottom)
  if (ball.y + ball.radius > CANVAS_HEIGHT || ball.y - ball.radius < 0) {
    ball.dy = -ball.dy;
  }

  // Paddle collision
  if (ball.x - ball.radius < leftPaddle.x + leftPaddle.width) {
    if (ball.y > leftPaddle.y && ball.y < leftPaddle.y + leftPaddle.height) {
      ball.dx = -ball.dx;
      // Optional: add some angle variation based on hit position
    } else {
      // Score for computer
      computerScore++;
      updateScores();
      resetBall();
    }
  }

  if (ball.x + ball.radius > rightPaddle.x) {
    if (ball.y > rightPaddle.y && ball.y < rightPaddle.y + rightPaddle.height) {
      ball.dx = -ball.dx;
    } else {
      // Score for player
      playerScore++;
      updateScores();
      resetBall();
    }
  }
}

// Reset ball to center
function resetBall() {
  ball.x = CANVAS_WIDTH / 2;
  ball.y = CANVAS_HEIGHT / 2;
  ball.dx = 4 * (Math.random() > 0.5 ? 1 : -1);
  ball.dy = 4 * (Math.random() > 0.5 ? 1 : -1);
}

// Draw everything
function draw() {
  clearCanvas();
  drawPaddle(leftPaddle);
  drawPaddle(rightPaddle);
  drawBall();
}

// Initialize game
resetGame();