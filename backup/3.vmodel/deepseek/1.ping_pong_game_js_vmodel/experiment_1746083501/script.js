// script.js
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    const leftScoreElement = document.getElementById('left-score');
    const rightScoreElement = document.getElementById('right-score');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const resetBtn = document.getElementById('reset-btn');

    // Game constants
    const PADDLE_WIDTH = 15;
    const PADDLE_HEIGHT = 100;
    const BALL_RADIUS = 10;
    const WINNING_SCORE = 11;
    const PADDLE_SPEED = 500;
    const INITIAL_BALL_SPEED = 300;
    const BALL_SPEED_INCREASE = 1.1;

    // Game state
    const gameState = {
        isRunning: false,
        isPaused: false,
        isGameOver: false,
        leftScore: 0,
        rightScore: 0,
        winningScore: WINNING_SCORE
    };

    // Game objects
    const leftPaddle = {
        x: 20,
        y: canvas.height / 2 - PADDLE_HEIGHT / 2,
        width: PADDLE_WIDTH,
        height: PADDLE_HEIGHT,
        velocity: 0
    };

    const rightPaddle = {
        x: canvas.width - 20 - PADDLE_WIDTH,
        y: canvas.height / 2 - PADDLE_HEIGHT / 2,
        width: PADDLE_WIDTH,
        height: PADDLE_HEIGHT,
        velocity: 0
    };

    const ball = {
        x: canvas.width / 2,
        y: canvas.height / 2,
        dx: INITIAL_BALL_SPEED,
        dy: INITIAL_BALL_SPEED,
        radius: BALL_RADIUS,
        speed: INITIAL_BALL_SPEED
    };

    // Sound effects
    const sounds = {
        paddleHit: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfQABAEAAgTGF2Y2UAb25lLgAABgBtY3Jvc29mdAAASW5kZXhEYXRhAACQAAAA'),
        wallHit: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfQABAEAAgTGF2Y2UAb25lLgAABgBtY3Jvc29mdAAASW5kZXhEYXRhAACQAAAA'),
        score: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfQABAEAAgTGF2Y2UAb25lLgAABgBtY3Jvc29mdAAASW5kZXhEYXRhAACQAAAA'),
        gameOver: new Audio('data:audio/wav;base64,UklGRl9vT19XQVZFZm10IBAAAAABAAEAQB8AAEAfQABAEAAgTGF2Y2UAb25lLgAABgBtY3Jvc29mdAAASW5kZXhEYXRhAACQAAAA')
    };

    // Initialize game
    function init() {
        canvas.width = 800;
        canvas.height = 500;
        resetGame();
        addEventListeners();
    }

    // Add event listeners
    function addEventListeners() {
        startBtn.addEventListener('click', startGame);
        pauseBtn.addEventListener('click', pauseGame);
        resetBtn.addEventListener('click', resetGame);

        document.addEventListener('keydown', (e) => {
            if (!gameState.isRunning || gameState.isPaused) return;

            switch (e.key) {
                case 'w':
                    leftPaddle.velocity = -PADDLE_SPEED;
                    break;
                case 's':
                    leftPaddle.velocity = PADDLE_SPEED;
                    break;
                case 'ArrowUp':
                    rightPaddle.velocity = -PADDLE_SPEED;
                    break;
                case 'ArrowDown':
                    rightPaddle.velocity = PADDLE_SPEED;
                    break;
            }
        });

        document.addEventListener('keyup', (e) => {
            if (e.key === 'w' || e.key === 's') {
                leftPaddle.velocity = 0;
            } else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
                rightPaddle.velocity = 0;
            }
        });
    }

    // Start game
    function startGame() {
        if (gameState.isGameOver) {
            resetGame();
        }
        gameState.isRunning = true;
        gameState.isPaused = false;
        gameLoop();
    }

    // Pause game
    function pauseGame() {
        gameState.isPaused = !gameState.isPaused;
        if (!gameState.isPaused) {
            gameLoop();
        }
    }

    // Reset game
    function resetGame() {
        gameState.isRunning = false;
        gameState.isPaused = false;
        gameState.isGameOver = false;
        gameState.leftScore = 0;
        gameState.rightScore = 0;

        leftPaddle.y = canvas.height / 2 - PADDLE_HEIGHT / 2;
        rightPaddle.y = canvas.height / 2 - PADDLE_HEIGHT / 2;
        leftPaddle.velocity = 0;
        rightPaddle.velocity = 0;

        resetBall();

        leftScoreElement.textContent = '0';
        rightScoreElement.textContent = '0';

        render();
    }

    // Game loop
    function gameLoop() {
        if (!gameState.isRunning || gameState.isPaused) return;

        update();
        render();

        requestAnimationFrame(gameLoop);
    }

    // Update game state
    function update() {
        updatePaddle(leftPaddle);
        updatePaddle(rightPaddle);
        updateBall();
        checkCollisions();
    }

    // Update paddle position
    function updatePaddle(paddle) {
        paddle.y += paddle.velocity * (1/60); // Assuming 60fps

        // Keep paddle within bounds
        if (paddle.y < 0) {
            paddle.y = 0;
        } else if (paddle.y + paddle.height > canvas.height) {
            paddle.y = canvas.height - paddle.height;
        }
    }

    // Update ball position
    function updateBall() {
        ball.x += ball.dx * (1/60);
        ball.y += ball.dy * (1/60);
    }

    // Check collisions
    function checkCollisions() {
        // Ball-wall collision (top/bottom)
        if (ball.y - ball.radius <= 0 || ball.y + ball.radius >= canvas.height) {
            ball.dy = -ball.dy;
            sounds.wallHit.play();
        }

        // Ball-paddle collision (left paddle)
        if (
            ball.x - ball.radius <= leftPaddle.x + leftPaddle.width &&
            ball.x - ball.radius >= leftPaddle.x &&
            ball.y >= leftPaddle.y &&
            ball.y <= leftPaddle.y + leftPaddle.height
        ) {
            ball.dx = Math.abs(ball.dx) * BALL_SPEED_INCREASE;
            ball.dy += leftPaddle.velocity * 0.1;
            sounds.paddleHit.play();
        }

        // Ball-paddle collision (right paddle)
        if (
            ball.x + ball.radius >= rightPaddle.x &&
            ball.x + ball.radius <= rightPaddle.x + rightPaddle.width &&
            ball.y >= rightPaddle.y &&
            ball.y <= rightPaddle.y + rightPaddle.height
        ) {
            ball.dx = -Math.abs(ball.dx) * BALL_SPEED_INCREASE;
            ball.dy += rightPaddle.velocity * 0.1;
            sounds.paddleHit.play();
        }

        // Score check
        if (ball.x - ball.radius <= 0) {
            // Right player scores
            gameState.rightScore++;
            rightScoreElement.textContent = gameState.rightScore;
            checkGameOver();
            resetBall();
            sounds.score.play();
        } else if (ball.x + ball.radius >= canvas.width) {
            // Left player scores
            gameState.leftScore++;
            leftScoreElement.textContent = gameState.leftScore;
            checkGameOver();
            resetBall();
            sounds.score.play();
        }
    }

    // Reset ball to center
    function resetBall() {
        ball.x = canvas.width / 2;
        ball.y = canvas.height / 2;
        ball.dx = (Math.random() > 0.5 ? 1 : -1) * INITIAL_BALL_SPEED;
        ball.dy = (Math.random() * 2 - 1) * INITIAL_BALL_SPEED;
        ball.speed = INITIAL_BALL_SPEED;
    }

    // Check if game is over
    function checkGameOver() {
        if (gameState.leftScore >= gameState.winningScore || gameState.rightScore >= gameState.winningScore) {
            gameState.isGameOver = true;
            gameState.isRunning = false;
            sounds.gameOver.play();
        }
    }

    // Render game
    function render() {
        // Clear canvas
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Draw center line
        ctx.strokeStyle = '#fff';
        ctx.setLineDash([10, 10]);
        ctx.beginPath();
        ctx.moveTo(canvas.width / 2, 0);
        ctx.lineTo(canvas.width / 2, canvas.height);
        ctx.stroke();
        ctx.setLineDash([]);

        // Draw paddles
        ctx.fillStyle = '#fff';
        ctx.fillRect(leftPaddle.x, leftPaddle.y, leftPaddle.width, leftPaddle.height);
        ctx.fillRect(rightPaddle.x, rightPaddle.y, rightPaddle.width, rightPaddle.height);

        // Draw ball
        ctx.beginPath();
        ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
        ctx.fill();

        // Draw game state
        if (!gameState.isRunning && !gameState.isGameOver) {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#fff';
            ctx.font = '30px Arial';
            ctx.textAlign = 'center';
            ctx.fillText('Press Start to begin', canvas.width / 2, canvas.height / 2);
        }

        if (gameState.isGameOver) {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#fff';
            ctx.font = '30px Arial';
            ctx.textAlign = 'center';
            const winner = gameState.leftScore > gameState.rightScore ? 'Left Player' : 'Right Player';
            ctx.fillText(`${winner} Wins!`, canvas.width / 2, canvas.height / 2 - 30);
            ctx.font = '20px Arial';
            ctx.fillText('Press Reset to play again', canvas.width / 2, canvas.height / 2 + 20);
        }
    }

    // Initialize the game
    init();
});