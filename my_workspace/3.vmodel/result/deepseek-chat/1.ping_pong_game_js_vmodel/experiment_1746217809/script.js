// script.js
// Game Constants
const GAME_STATES = {
    START: 'START',
    PLAYING: 'PLAYING',
    PAUSED: 'PAUSED',
    GAME_OVER: 'GAME_OVER'
};

// Game Configuration
const config = {
    canvasWidth: 800,
    canvasHeight: 600,
    paddleWidth: 15,
    paddleHeight: 100,
    paddleSpeed: 300,
    ballRadius: 10,
    initialBallSpeed: 400,
    maxSpeedMultiplier: 2.0,
    winningScore: 11,
    colors: {
        background: '#000000',
        paddles: '#FFFFFF',
        ball: '#FFFFFF',
        text: '#FFFFFF'
    }
};

// Game Objects
let gameState = GAME_STATES.START;
let canvas, ctx;
let lastTime = 0;
let accumulatedTime = 0;
let timeStep = 1000 / 60; // 60 FPS

// Paddle objects
const paddles = {
    player1: {
        x: 50,
        y: config.canvasHeight / 2 - config.paddleHeight / 2,
        width: config.paddleWidth,
        height: config.paddleHeight,
        speed: config.paddleSpeed,
        direction: 0
    },
    player2: {
        x: config.canvasWidth - 50 - config.paddleWidth,
        y: config.canvasHeight / 2 - config.paddleHeight / 2,
        width: config.paddleWidth,
        height: config.paddleHeight,
        speed: config.paddleSpeed,
        direction: 0
    }
};

// Ball object
const ball = {
    x: config.canvasWidth / 2,
    y: config.canvasHeight / 2,
    radius: config.ballRadius,
    velocity: { x: 0, y: 0 },
    speed: config.initialBallSpeed,
    speedMultiplier: 1.0,
    hitCount: 0
};

// Score object
const score = {
    player1: 0,
    player2: 0,
    winningScore: config.winningScore
};

// Input state
const inputState = {
    player1Up: false,
    player1Down: false,
    player2Up: false,
    player2Down: false,
    pause: false
};

// Audio assets
const audio = {
    paddleHit: new Audio(),
    scoreSound: new Audio(),
    wallBounce: new Audio()
};

// DOM Elements
const startScreen = document.getElementById('startScreen');
const pauseScreen = document.getElementById('pauseScreen');
const gameOverScreen = document.getElementById('gameOverScreen');
const startButton = document.getElementById('startButton');
const resumeButton = document.getElementById('resumeButton');
const playAgainButton = document.getElementById('playAgainButton');
const winnerText = document.getElementById('winnerText');

// Initialize the game
function initializeGame() {
    canvas = document.getElementById('gameCanvas');
    ctx = canvas.getContext('2d');
    
    // Set canvas dimensions
    canvas.width = config.canvasWidth;
    canvas.height = config.canvasHeight;
    
    // Initialize audio
    initializeAudio();
    
    // Set up event listeners
    setupEventListeners();
    
    // Reset game state
    resetGame();
    
    // Start the game loop
    requestAnimationFrame(gameLoop);
}

// Initialize audio assets
function initializeAudio() {
    // These would be replaced with actual sound files in a real implementation
    audio.paddleHit.src = 'data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...';
    audio.scoreSound.src = 'data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...';
    audio.wallBounce.src = 'data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...';
    
    // Set volumes
    audio.paddleHit.volume = 0.7;
    audio.scoreSound.volume = 0.8;
    audio.wallBounce.volume = 0.5;
}

// Set up event listeners
function setupEventListeners() {
    // Keyboard input
    document.addEventListener('keydown', (e) => {
        switch(e.code) {
            case 'KeyW': inputState.player1Up = true; break;
            case 'KeyS': inputState.player1Down = true; break;
            case 'ArrowUp': inputState.player2Up = true; break;
            case 'ArrowDown': inputState.player2Down = true; break;
            case 'Escape': inputState.pause = true; break;
        }
    });
    
    document.addEventListener('keyup', (e) => {
        switch(e.code) {
            case 'KeyW': inputState.player1Up = false; break;
            case 'KeyS': inputState.player1Down = false; break;
            case 'ArrowUp': inputState.player2Up = false; break;
            case 'ArrowDown': inputState.player2Down = false; break;
            case 'Escape': inputState.pause = false; break;
        }
    });
    
    // UI buttons
    startButton.addEventListener('click', startGame);
    resumeButton.addEventListener('click', resumeGame);
    playAgainButton.addEventListener('click', restartGame);
}

// Reset game to initial state
function resetGame() {
    // Reset scores
    score.player1 = 0;
    score.player2 = 0;
    
    // Reset paddles
    paddles.player1.y = config.canvasHeight / 2 - config.paddleHeight / 2;
    paddles.player2.y = config.canvasHeight / 2 - config.paddleHeight / 2;
    
    // Reset ball
    resetBall();
}

// Reset ball to center with random direction
function resetBall() {
    ball.x = config.canvasWidth / 2;
    ball.y = config.canvasHeight / 2;
    ball.speedMultiplier = 1.0;
    ball.hitCount = 0;
    
    // Random initial direction (left or right) with slight vertical variation
    const angle = Math.random() * Math.PI / 4 - Math.PI / 8; // -22.5 to 22.5 degrees
    const direction = Math.random() > 0.5 ? 1 : -1;
    
    ball.velocity = {
        x: direction * Math.cos(angle),
        y: Math.sin(angle)
    };
}

// Start the game
function startGame() {
    gameState = GAME_STATES.PLAYING;
    startScreen.classList.add('hidden');
    pauseScreen.classList.add('hidden');
    gameOverScreen.classList.add('hidden');
    resetGame();
}

// Pause the game
function pauseGame() {
    gameState = GAME_STATES.PAUSED;
    pauseScreen.classList.remove('hidden');
}

// Resume the game
function resumeGame() {
    gameState = GAME_STATES.PLAYING;
    pauseScreen.classList.add('hidden');
}

// End the game with a winner
function gameOver(winner) {
    gameState = GAME_STATES.GAME_OVER;
    winnerText.textContent = `${winner} WINS!`;
    gameOverScreen.classList.remove('hidden');
}

// Restart the game
function restartGame() {
    gameState = GAME_STATES.START;
    gameOverScreen.classList.add('hidden');
    startScreen.classList.remove('hidden');
}

// Main game loop
function gameLoop(timestamp) {
    if (!lastTime) {
        lastTime = timestamp;
    }
    
    let deltaTime = timestamp - lastTime;
    lastTime = timestamp;
    
    // Accumulate time for fixed time step updates
    accumulatedTime += deltaTime;
    
    while (accumulatedTime >= timeStep) {
        update(timeStep / 1000); // Convert to seconds
        accumulatedTime -= timeStep;
    }
    
    render();
    requestAnimationFrame(gameLoop);
}

// Update game state
function update(deltaTime) {
    if (gameState !== GAME_STATES.PLAYING) return;
    
    // Check for pause
    if (inputState.pause) {
        pauseGame();
        inputState.pause = false;
        return;
    }
    
    // Update paddle positions
    updatePaddlePositions(deltaTime);
    
    // Update ball position
    updateBallPosition(deltaTime);
    
    // Check collisions
    checkCollisions();
}

// Update paddle positions based on input
function updatePaddlePositions(deltaTime) {
    // Player 1 movement
    if (inputState.player1Up && !inputState.player1Down) {
        paddles.player1.direction = -1;
    } else if (inputState.player1Down && !inputState.player1Up) {
        paddles.player1.direction = 1;
    } else {
        paddles.player1.direction = 0;
    }
    
    // Player 2 movement
    if (inputState.player2Up && !inputState.player2Down) {
        paddles.player2.direction = -1;
    } else if (inputState.player2Down && !inputState.player2Up) {
        paddles.player2.direction = 1;
    } else {
        paddles.player2.direction = 0;
    }
    
    // Update positions
    paddles.player1.y += paddles.player1.direction * paddles.player1.speed * deltaTime;
    paddles.player2.y += paddles.player2.direction * paddles.player2.speed * deltaTime;
    
    // Constrain paddles to canvas
    paddles.player1.y = Math.max(0, Math.min(config.canvasHeight - paddles.player1.height, paddles.player1.y));
    paddles.player2.y = Math.max(0, Math.min(config.canvasHeight - paddles.player2.height, paddles.player2.y));
}

// Update ball position
function updateBallPosition(deltaTime) {
    ball.x += ball.velocity.x * ball.speed * ball.speedMultiplier * deltaTime;
    ball.y += ball.velocity.y * ball.speed * ball.speedMultiplier * deltaTime;
}

// Check for collisions
function checkCollisions() {
    // Wall collisions (top and bottom)
    if (ball.y - ball.radius <= 0 || ball.y + ball.radius >= config.canvasHeight) {
        ball.velocity.y *= -1;
        audio.wallBounce.play();
    }
    
    // Paddle collisions
    checkPaddleCollision(paddles.player1, 1);
    checkPaddleCollision(paddles.player2, -1);
    
    // Scoring (left and right walls)
    if (ball.x - ball.radius <= 0) {
        // Player 2 scores
        score.player2++;
        audio.scoreSound.play();
        updateScoreDisplay();
        
        if (score.player2 >= score.winningScore) {
            gameOver('PLAYER 2');
        } else {
            resetBall();
        }
    } else if (ball.x + ball.radius >= config.canvasWidth) {
        // Player 1 scores
        score.player1++;
        audio.scoreSound.play();
        updateScoreDisplay();
        
        if (score.player1 >= score.winningScore) {
            gameOver('PLAYER 1');
        } else {
            resetBall();
        }
    }
}

// Check collision with a paddle
function checkPaddleCollision(paddle, direction) {
    // Check if ball is in the paddle's x-range
    if ((direction === 1 && ball.x - ball.radius <= paddle.x + paddle.width && ball.x + ball.radius >= paddle.x) ||
        (direction === -1 && ball.x + ball.radius >= paddle.x && ball.x - ball.radius <= paddle.x + paddle.width)) {
        
        // Check if ball is in the paddle's y-range
        if (ball.y + ball.radius >= paddle.y && ball.y - ball.radius <= paddle.y + paddle.height) {
            // Calculate hit factor (-0.5 to 0.5 based on where ball hits paddle)
            const hitFactor = ((ball.y - (paddle.y + paddle.height / 2)) / (paddle.height / 2)) * 0.5;
            
            // Reverse x direction and adjust y direction based on hit factor
            ball.velocity.x = direction * Math.abs(ball.velocity.x);
            ball.velocity.y += hitFactor;
            
            // Normalize velocity to maintain consistent speed
            const length = Math.sqrt(ball.velocity.x * ball.velocity.x + ball.velocity.y * ball.velocity.y);
            ball.velocity.x /= length;
            ball.velocity.y /= length;
            
            // Increase speed after each hit (capped at max speed multiplier)
            ball.hitCount++;
            ball.speedMultiplier = Math.min(1.0 + (ball.hitCount * 0.05), config.maxSpeedMultiplier);
            
            audio.paddleHit.play();
        }
    }
}

// Update score display
function updateScoreDisplay() {
    // Scores are rendered in the render function
}

// Render the game
function render() {
    // Clear canvas
    ctx.fillStyle = config.colors.background;
    ctx.fillRect(0, 0, config.canvasWidth, config.canvasHeight);
    
    // Draw center line
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
    ctx.setLineDash([10, 10]);
    ctx.beginPath();
    ctx.moveTo(config.canvasWidth / 2, 0);
    ctx.lineTo(config.canvasWidth / 2, config.canvasHeight);
    ctx.stroke();
    ctx.setLineDash([]);
    
    // Draw paddles
    ctx.fillStyle = config.colors.paddles;
    ctx.fillRect(paddles.player1.x, paddles.player1.y, paddles.player1.width, paddles.player1.height);
    ctx.fillRect(paddles.player2.x, paddles.player2.y, paddles.player2.width, paddles.player2.height);
    
    // Draw ball
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
    ctx.fillStyle = config.colors.ball;
    ctx.fill();
    
    // Draw scores
    ctx.font = '32px Arial';
    ctx.fillStyle = config.colors.text;
    ctx.textAlign = 'center';
    ctx.fillText(score.player1.toString(), 200, 50);
    ctx.fillText(score.player2.toString(), 600, 50);
}

// Start the game when the page loads
window.addEventListener('load', initializeGame);