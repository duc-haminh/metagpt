// script.js
document.addEventListener('DOMContentLoaded', () => {
    // Game constants
    const GRID_SIZE = 20;
    const CELL_SIZE = 20;
    const INITIAL_SPEED = 150;
    const SPEED_INCREMENT = 5;
    const MAX_SPEED = 50;
    
    // Game elements
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    const scoreElement = document.getElementById('score');
    const highScoreElement = document.getElementById('high-score');
    const finalScoreElement = document.getElementById('final-score');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const restartBtn = document.getElementById('restart-btn');
    const gameOverElement = document.querySelector('.game-over');
    
    // Game state
    let snake = [];
    let food = {};
    let direction = 'right';
    let nextDirection = 'right';
    let gameSpeed = INITIAL_SPEED;
    let score = 0;
    let highScore = localStorage.getItem('snakeHighScore') || 0;
    let gameLoop;
    let gameState = 'START'; // START, PLAY, PAUSE, GAME_OVER
    
    // Initialize game
    function initGame() {
        snake = [
            {x: 5, y: 10},
            {x: 4, y: 10},
            {x: 3, y: 10}
        ];
        direction = 'right';
        nextDirection = 'right';
        gameSpeed = INITIAL_SPEED;
        score = 0;
        scoreElement.textContent = score;
        highScoreElement.textContent = highScore;
        generateFood();
        gameState = 'PLAY';
        
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        gameOverElement.style.display = 'none';
    }
    
    // Generate food at random position
    function generateFood() {
        const foodX = Math.floor(Math.random() * GRID_SIZE);
        const foodY = Math.floor(Math.random() * GRID_SIZE);
        
        // Make sure food doesn't spawn on snake
        for (let segment of snake) {
            if (segment.x === foodX && segment.y === foodY) {
                return generateFood();
            }
        }
        
        food = {
            x: foodX,
            y: foodY
        };
    }
    
    // Main game loop
    function gameUpdate() {
        if (gameState !== 'PLAY') return;
        
        // Update direction
        direction = nextDirection;
        
        // Move snake
        const head = {...snake[0]};
        
        switch (direction) {
            case 'up':
                head.y--;
                break;
            case 'down':
                head.y++;
                break;
            case 'left':
                head.x--;
                break;
            case 'right':
                head.x++;
                break;
        }
        
        // Check collisions
        if (
            head.x < 0 || head.x >= GRID_SIZE ||
            head.y < 0 || head.y >= GRID_SIZE ||
            snake.some(segment => segment.x === head.x && segment.y === head.y)
        ) {
            gameOver();
            return;
        }
        
        // Add new head
        snake.unshift(head);
        
        // Check food collision
        if (head.x === food.x && head.y === food.y) {
            // Increase score
            score += 10;
            scoreElement.textContent = score;
            
            // Increase speed (up to max)
            if (gameSpeed > MAX_SPEED) {
                gameSpeed -= SPEED_INCREMENT;
                clearInterval(gameLoop);
                gameLoop = setInterval(gameUpdate, gameSpeed);
            }
            
            // Generate new food
            generateFood();
        } else {
            // Remove tail if no food eaten
            snake.pop();
        }
        
        // Render game
        render();
    }
    
    // Render game
    function render() {
        // Clear canvas
        ctx.fillStyle = '#ecf0f1';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw grid
        ctx.strokeStyle = '#bdc3c7';
        ctx.lineWidth = 0.5;
        for (let i = 0; i < GRID_SIZE; i++) {
            ctx.beginPath();
            ctx.moveTo(i * CELL_SIZE, 0);
            ctx.lineTo(i * CELL_SIZE, GRID_SIZE * CELL_SIZE);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(0, i * CELL_SIZE);
            ctx.lineTo(GRID_SIZE * CELL_SIZE, i * CELL_SIZE);
            ctx.stroke();
        }
        
        // Draw snake
        snake.forEach((segment, index) => {
            ctx.fillStyle = index === 0 ? '#2ecc71' : '#27ae60';
            ctx.fillRect(
                segment.x * CELL_SIZE, 
                segment.y * CELL_SIZE, 
                CELL_SIZE, 
                CELL_SIZE
            );
            
            ctx.strokeStyle = '#fff';
            ctx.strokeRect(
                segment.x * CELL_SIZE, 
                segment.y * CELL_SIZE, 
                CELL_SIZE, 
                CELL_SIZE
            );
        });
        
        // Draw food
        ctx.fillStyle = '#e74c3c';
        ctx.beginPath();
        ctx.arc(
            food.x * CELL_SIZE + CELL_SIZE / 2, 
            food.y * CELL_SIZE + CELL_SIZE / 2, 
            CELL_SIZE / 2, 
            0, 
            Math.PI * 2
        );
        ctx.fill();
    }
    
    // Game over
    function gameOver() {
        gameState = 'GAME_OVER';
        clearInterval(gameLoop);
        
        // Update high score
        if (score > highScore) {
            highScore = score;
            localStorage.setItem('snakeHighScore', highScore);
            highScoreElement.textContent = highScore;
        }
        
        // Show game over screen
        finalScoreElement.textContent = score;
        gameOverElement.style.display = 'block';
        startBtn.disabled = false;
        pauseBtn.disabled = true;
    }
    
    // Pause game
    function pauseGame() {
        if (gameState === 'PLAY') {
            gameState = 'PAUSE';
            clearInterval(gameLoop);
            pauseBtn.textContent = 'Resume';
            
            // Draw pause overlay
            ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            ctx.fillStyle = '#fff';
            ctx.font = '30px Arial';
            ctx.textAlign = 'center';
            ctx.fillText('PAUSED', canvas.width / 2, canvas.height / 2);
        } else if (gameState === 'PAUSE') {
            gameState = 'PLAY';
            pauseBtn.textContent = 'Pause';
            gameLoop = setInterval(gameUpdate, gameSpeed);
        }
    }
    
    // Event listeners
    startBtn.addEventListener('click', () => {
        initGame();
        gameLoop = setInterval(gameUpdate, gameSpeed);
    });
    
    pauseBtn.addEventListener('click', pauseGame);
    
    restartBtn.addEventListener('click', () => {
        initGame();
        gameLoop = setInterval(gameUpdate, gameSpeed);
    });
    
    document.addEventListener('keydown', (e) => {
        if (gameState !== 'PLAY') return;
        
        switch (e.key) {
            case 'ArrowUp':
            case 'w':
            case 'W':
                if (direction !== 'down') nextDirection = 'up';
                break;
            case 'ArrowDown':
            case 's':
            case 'S':
                if (direction !== 'up') nextDirection = 'down';
                break;
            case 'ArrowLeft':
            case 'a':
            case 'A':
                if (direction !== 'right') nextDirection = 'left';
                break;
            case 'ArrowRight':
            case 'd':
            case 'D':
                if (direction !== 'left') nextDirection = 'right';
                break;
            case ' ':
                pauseGame();
                break;
        }
    });
    
    // Initialize
    highScoreElement.textContent = highScore;
    render();
});