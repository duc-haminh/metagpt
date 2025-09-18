// script.js
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const startButton = document.getElementById('startButton');
    const pauseButton = document.getElementById('pauseButton');
    const resetButton = document.getElementById('resetButton');
    const restartButton = document.getElementById('restartButton');
    const gameMenu = document.getElementById('gameMenu');
    const gameOver = document.getElementById('gameOver');
    const winnerText = document.getElementById('winnerText');
    const paddleHitSound = document.getElementById('paddleHitSound');
    const wallHitSound = document.getElementById('wallHitSound');
    the scoreSound = document.getElementById('scoreSound');

    // Game objects
    const paddle1 = {
        x: 20,
        y: canvas.height / 2 - 50,
        width: 15,
        height: 100,
        speed: 8,
        color: '#FFFFFF',
        score: 0
    };

    const paddle2 = {
        x: canvas.width - 35,
        y: canvas.height / 2 - 50,
        width: 15,
        height: 100,
        speed: 8,
        color: '#FFFFFF',
        score: 0
    };

    const ball = {
        x: canvas.width / 2,
        y: canvas.height / 2,
        radius: 10,
        color: '#FFFFFF',
        speedX: 5,
        speedY: 5,
        speedIncrement: 0.5
    };

    // Game state
    const gameState = {
        current: 'MENU', // MENU, PLAYING, PAUSED, GAME_OVER
        winningScore: 11,
        frameRate: 60,
        lastTime: 0,
        animationId: null
    };

    // Key states
    const keys = {
        w: false,
        s: false,
        ArrowUp: false,
        ArrowDown: false
    };

    // Event listeners
    startButton.addEventListener('click', startGame);
    pauseButton.addEventListener('click', pauseGame);
    resetButton.addEventListener('click', resetGame);
    restartButton.addEventListener('click', resetGame);

    document.addEventListener('keydown', (e) => {
        if (e.key in keys) {
            keys[e.key] = true;
        }
    });

    document.addEventListener('keyup', (e) => {
        if (e.key in keys) {
            keys[e.key] = false;
        }
    });

    // Game functions
    function startGame() {
        if (gameState.current === 'MENU' || gameState.current === 'GAME_OVER') {
            resetGame();
            gameState.current = 'PLAYING';
            gameMenu.style.display = 'none';
            gameOver.style.display = 'none';
            pauseButton.disabled = false;
            gameLoop();
        } else if (gameState.current === 'PAUSED') {
            gameState.current = 'PLAYING';
            pauseButton.textContent = 'Pause';
            gameLoop();
        }
    }

    function pauseGame() {
        if (gameState.current === 'PLAYING') {
            gameState.current = 'PAUSED';
            pauseButton.textContent = 'Resume';
            cancelAnimationFrame(gameState.animationId);
        }
    }

    function endGame() {
        gameState.current = 'GAME_OVER';
        cancelAnimationFrame(gameState.animationId);
        gameOver.style.display = 'flex';
        winnerText.textContent = paddle1.score >= gameState.winningScore ? 'Player 1 Wins!' : 'Player 2 Wins!';
    }

    function resetGame() {
        // Reset paddles
        paddle1.y = canvas.height / 2 - 50;
        paddle2.y = canvas.height / 2 - 50;
        paddle1.score = 0;
        paddle2.score = 0;

        // Reset ball
        ball.x = canvas.width / 2;
        ball.y = canvas.height / 2;
        ball.speedX = 5 * (Math.random() > 0.5 ? 1 : -1);
        ball.speedY = 5 * (Math.random() > 0.5 ? 1 : -1);

        // Reset game state
        gameState.current = 'MENU';
        gameMenu.style.display = 'flex';
        gameOver.style.display = 'none';
        pauseButton.textContent = 'Pause';
        pauseButton.disabled = true;

        // Clear any existing animation
        if (gameState.animationId) {
            cancelAnimationFrame(gameState.animationId);
        }

        // Redraw
        draw();
    }

    function update(deltaTime) {
        if (gameState.current !== 'PLAYING') return;

        // Move paddles
        if (keys.w && paddle1.y > 0) {
            paddle1.y -= paddle1.speed;
        }
        if (keys.s && paddle1.y < canvas.height - paddle1.height) {
            paddle1.y += paddle1.speed;
        }
        if (keys.ArrowUp && paddle2.y > 0) {
            paddle2.y -= paddle2.speed;
        }
        if (keys.ArrowDown && paddle2.y < canvas.height - paddle2.height) {
            paddle2.y += paddle2.speed;
        }

        // Move ball
        ball.x += ball.speedX;
        ball.y += ball.speedY;

        // Wall collision (top and bottom)
        if (ball.y <= ball.radius || ball.y >= canvas.height - ball.radius) {
            ball.speedY = -ball.speedY;
            wallHitSound.currentTime = 0;
            wallHitSound.play();
        }

        // Paddle collision
        if (
            ball.x - ball.radius <= paddle1.x + paddle1.width &&
            ball.y >= paddle1.y &&
            ball.y <= paddle1.y + paddle1.height
        ) {
            ball.speedX = Math.abs(ball.speedX) + ball.speedIncrement;
            ball.speedY += (Math.random() - 0.5) * 2; // Add some randomness
            paddleHitSound.currentTime = 0;
            paddleHitSound.play();
        }

        if (
            ball.x + ball.radius >= paddle2.x &&
            ball.y >= paddle2.y &&
            ball.y <= paddle2.y + paddle2.height
        ) {
            ball.speedX = -Math.abs(ball.speedX) - ball.speedIncrement;
            ball.speedY += (Math.random() - 0.5) * 2; // Add some randomness
            paddleHitSound.currentTime = 0;
            paddleHitSound.play();
        }

        // Scoring
        if (ball.x <= 0) {
            paddle2.score++;
            scoreSound.currentTime = 0;
            scoreSound.play();
            resetBall();
        } else if (ball.x >= canvas.width) {
            paddle1.score++;
            scoreSound.currentTime = 0;
            scoreSound.play();
            resetBall();
        }

        // Check win condition
        if (paddle1.score >= gameState.winningScore || paddle2.score >= gameState.winningScore) {
            endGame();
        }
    }

    function resetBall() {
        ball.x = canvas.width / 2;
        ball.y = canvas.height / 2;
        ball.speedX = 5 * (Math.random() > 0.5 ? 1 : -1);
        ball.speedY = 5 * (Math.random() > 0.5 ? 1 : -1);
    }

    function draw() {
        // Clear canvas
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Draw center line
        ctx.strokeStyle = '#333';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.setLineDash([10, 10]);
        ctx.moveTo(canvas.width / 2, 0);
        ctx.lineTo(canvas.width / 2, canvas.height);
        ctx.stroke();
        ctx.setLineDash([]);

        // Draw paddles
        ctx.fillStyle = paddle1.color;
        ctx.fillRect(paddle1.x, paddle1.y, paddle1.width, paddle1.height);

        ctx.fillStyle = paddle2.color;
        ctx.fillRect(paddle2.x, paddle2.y, paddle2.width, paddle2.height);

        // Draw ball
        ctx.fillStyle = ball.color;
        ctx.beginPath();
        ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
        ctx.fill();

        // Draw scores
        ctx.font = '30px Arial';
        ctx.fillStyle = '#FFFFFF';
        ctx.fillText(paddle1.score, canvas.width / 4, 50);
        ctx.fillText(paddle2.score, (canvas.width / 4) * 3, 50);

        // Draw game state
        if (gameState.current === 'PAUSED') {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#FFFFFF';
            ctx.font = '48px Arial';
            ctx.textAlign = 'center';
            ctx.fillText('PAUSED', canvas.width / 2, canvas.height / 2);
            ctx.textAlign = 'left';
        }
    }

    function gameLoop(timestamp) {
        const deltaTime = timestamp - gameState.lastTime;
        gameState.lastTime = timestamp;

        update(deltaTime);
        draw();

        if (gameState.current === 'PLAYING') {
            gameState.animationId = requestAnimationFrame(gameLoop);
        }
    }

    // Initial draw
    draw();
});