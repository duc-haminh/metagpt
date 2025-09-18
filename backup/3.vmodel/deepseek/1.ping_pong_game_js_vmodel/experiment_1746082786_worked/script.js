// script.js
document.addEventListener('DOMContentLoaded', () => {
    // Game constants
    const CANVAS_WIDTH = 800;
    const CANVAS_HEIGHT = 600;
    const PADDLE_WIDTH = 20;
    const PADDLE_HEIGHT = 100;
    const BALL_SIZE = 10;
    const PADDLE_SPEED = 8;
    const INITIAL_BALL_SPEED = 5;
    const WINNING_SCORE = 5;
    
    // Game state
    const GameState = {
        START: 'START',
        PLAYING: 'PLAYING',
        PAUSED: 'PAUSED',
        GAME_OVER: 'GAME_OVER'
    };
    
    // Game variables
    let canvas, ctx;
    let gameState = GameState.START;
    let leftPaddle, rightPaddle;
    let ball;
    let player1Score = 0;
    let player2Score = 0;
    let hitCount = 0;
    let animationId;
    let lastTime = 0;
    
    // Sound effects
    const sounds = {
        paddleHit: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...'),
        wallHit: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...'),
        score: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...'),
        gameOver: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU...')
    };
    
    // Initialize game
    function init() {
        canvas = document.getElementById('game-canvas');
        ctx = canvas.getContext('2d');
        
        // Set canvas dimensions
        canvas.width = CANVAS_WIDTH;
        canvas.height = CANVAS_HEIGHT;
        
        // Initialize paddles
        leftPaddle = {
            x: 20,
            y: CANVAS_HEIGHT / 2 - PADDLE_HEIGHT / 2,
            width: PADDLE_WIDTH,
            height: PADDLE_HEIGHT,
            speed: PADDLE_SPEED
        };
        
        rightPaddle = {
            x: CANVAS_WIDTH - 20 - PADDLE_WIDTH,
            y: CANVAS_HEIGHT / 2 - PADDLE_HEIGHT / 2,
            width: PADDLE_WIDTH,
            height: PADDLE_HEIGHT,
            speed: PADDLE_SPEED
        };
        
        // Initialize ball
        resetBall();
        
        // Event listeners
        document.addEventListener('keydown', handleKeyDown);
        document.addEventListener('keyup', handleKeyUp);
        
        // Start game
        showMessage('Press ENTER to Start');
    }
    
    // Reset ball to center
    function resetBall() {
        ball = {
            x: CANVAS_WIDTH / 2,
            y: CANVAS_HEIGHT / 2,
            radius: BALL_SIZE,
            speedX: INITIAL_BALL_SPEED * (Math.random() > 0.5 ? 1 : -1),
            speedY: INITIAL_BALL_SPEED * (Math.random() > 0.5 ? 1 : -1)
        };
        hitCount = 0;
    }
    
    // Show game message
    function showMessage(text) {
        const message = document.getElementById('game-message');
        message.textContent = text;
        message.style.opacity = 1;
    }
    
    // Hide game message
    function hideMessage() {
        const message = document.getElementById('game-message');
        message.style.opacity = 0;
    }
    
    // Start game
    function startGame() {
        if (gameState === GameState.START || gameState === GameState.GAME_OVER) {
            player1Score = 0;
            player2Score = 0;
            document.getElementById('player1-score').textContent = '0';
            document.getElementById('player2-score').textContent = '0';
        }
        
        gameState = GameState.PLAYING;
        hideMessage();
        lastTime = performance.now();
        animationId = requestAnimationFrame(gameLoop);
    }
    
    // Pause game
    function pauseGame() {
        if (gameState === GameState.PLAYING) {
            gameState = GameState.PAUSED;
            showMessage('PAUSED\nPress SPACE to Resume');
            cancelAnimationFrame(animationId);
        }
    }
    
    // Resume game
    function resumeGame() {
        if (gameState === GameState.PAUSED) {
            gameState = GameState.PLAYING;
            hideMessage();
            lastTime = performance.now();
            animationId = requestAnimationFrame(gameLoop);
        }
    }
    
    // End game
    function endGame(winner) {
        gameState = GameState.GAME_OVER;
        showMessage(`${winner} WINS!\nPress ENTER to Restart`);
        cancelAnimationFrame(animationId);
        sounds.gameOver.play();
    }
    
    // Game loop
    function gameLoop(timestamp) {
        const deltaTime = timestamp - lastTime;
        lastTime = timestamp;
        
        updateGame(deltaTime);
        render();
        
        if (gameState === GameState.PLAYING) {
            animationId = requestAnimationFrame(gameLoop);
        }
    }
    
    // Update game state
    function updateGame(deltaTime) {
        // Update paddles
        updatePaddles();
        
        // Update ball
        ball.x += ball.speedX * (deltaTime / 16);
        ball.y += ball.speedY * (deltaTime / 16);
        
        // Check collisions
        checkWallCollision();
        checkPaddleCollision();
        
        // Check score
        checkScore();
    }
    
    // Update paddle positions
    function updatePaddles() {
        // Left paddle
        if (keys['w'] && leftPaddle.y > 0) {
            leftPaddle.y -= leftPaddle.speed;
        }
        if (keys['s'] && leftPaddle.y < CANVAS_HEIGHT - leftPaddle.height) {
            leftPaddle.y += leftPaddle.speed;
        }
        
        // Right paddle
        if (keys['ArrowUp'] && rightPaddle.y > 0) {
            rightPaddle.y -= rightPaddle.speed;
        }
        if (keys['ArrowDown'] && rightPaddle.y < CANVAS_HEIGHT - rightPaddle.height) {
            rightPaddle.y += rightPaddle.speed;
        }
    }
    
    // Check wall collision
    function checkWallCollision() {
        // Top and bottom walls
        if (ball.y - ball.radius <= 0 || ball.y + ball.radius >= CANVAS_HEIGHT) {
            ball.speedY = -ball.speedY;
            sounds.wallHit.play();
            
            // Add visual effect
            if (ball.y - ball.radius <= 0) {
                ball.y = ball.radius;
            } else {
                ball.y = CANVAS_HEIGHT - ball.radius;
            }
        }
    }
    
    // Check paddle collision
    function checkPaddleCollision() {
        // Left paddle
        if (
            ball.x - ball.radius <= leftPaddle.x + leftPaddle.width &&
            ball.x + ball.radius >= leftPaddle.x &&
            ball.y + ball.radius >= leftPaddle.y &&
            ball.y - ball.radius <= leftPaddle.y + leftPaddle.height
        ) {
            ball.speedX = Math.abs(ball.speedX) * 1.05; // Increase speed
            ball.speedY = ((ball.y - (leftPaddle.y + leftPaddle.height / 2)) / (leftPaddle.height / 2)) * 5;
            ball.x = leftPaddle.x + leftPaddle.width + ball.radius;
            hitCount++;
            sounds.paddleHit.play();
        }
        
        // Right paddle
        if (
            ball.x + ball.radius >= rightPaddle.x &&
            ball.x - ball.radius <= rightPaddle.x + rightPaddle.width &&
            ball.y + ball.radius >= rightPaddle.y &&
            ball.y - ball.radius <= rightPaddle.y + rightPaddle.height
        ) {
            ball.speedX = -Math.abs(ball.speedX) * 1.05; // Increase speed
            ball.speedY = ((ball.y - (rightPaddle.y + rightPaddle.height / 2)) / (rightPaddle.height / 2)) * 5;
            ball.x = rightPaddle.x - ball.radius;
            hitCount++;
            sounds.paddleHit.play();
        }
    }
    
    // Check score
    function checkScore() {
        if (ball.x - ball.radius <= 0) {
            // Player 2 scores
            player2Score++;
            document.getElementById('player2-score').textContent = player2Score;
            sounds.score.play();
            resetBall();
            
            if (player2Score >= WINNING_SCORE) {
                endGame('PLAYER 2');
            }
        } else if (ball.x + ball.radius >= CANVAS_WIDTH) {
            // Player 1 scores
            player1Score++;
            document.getElementById('player1-score').textContent = player1Score;
            sounds.score.play();
            resetBall();
            
            if (player1Score >= WINNING_SCORE) {
                endGame('PLAYER 1');
            }
        }
    }
    
    // Render game
    function render() {
        // Clear canvas
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
        
        // Draw center line
        ctx.strokeStyle = '#333';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.setLineDash([10, 10]);
        ctx.moveTo(CANVAS_WIDTH / 2, 0);
        ctx.lineTo(CANVAS_WIDTH / 2, CANVAS_HEIGHT);
        ctx.stroke();
        ctx.setLineDash([]);
        
        // Draw paddles
        ctx.fillStyle = '#fff';
        ctx.fillRect(leftPaddle.x, leftPaddle.y, leftPaddle.width, leftPaddle.height);
        ctx.fillRect(rightPaddle.x, rightPaddle.y, rightPaddle.width, rightPaddle.height);
        
        // Draw ball
        ctx.beginPath();
        ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
        ctx.fillStyle = '#fff';
        ctx.fill();
        
        // Ball trail effect
        for (let i = 1; i < 5; i++) {
            const alpha = 0.2 - (i * 0.04);
            if (alpha > 0) {
                ctx.beginPath();
                ctx.arc(
                    ball.x - ball.speedX * i * 0.5,
                    ball.y - ball.speedY * i * 0.5,
                    ball.radius * (1 - i * 0.1),
                    0,
                    Math.PI * 2
                );
                ctx.fillStyle = `rgba(255, 255, 255, ${alpha})`;
                ctx.fill();
            }
        }
    }
    
    // Keyboard input handling
    const keys = {};
    
    function handleKeyDown(e) {
        keys[e.key] = true;
        
        // Game control
        if (e.key === 'Enter') {
            if (gameState === GameState.START || gameState === GameState.GAME_OVER) {
                startGame();
            }
        } else if (e.key === ' ') {
            if (gameState === GameState.PLAYING) {
                pauseGame();
            } else if (gameState === GameState.PAUSED) {
                resumeGame();
            }
        }
    }
    
    function handleKeyUp(e) {
        keys[e.key] = false;
    }
    
    // Initialize the game
    init();
});