// script.js
document.addEventListener('DOMContentLoaded', () => {
    // Game constants
    const GRID_SIZE = 20;
    const CELL_SIZE = 20;
    const INITIAL_SPEED = 150;
    const SPEED_INCREMENT = 2;
    
    // Game elements
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    const scoreDisplay = document.getElementById('score');
    const highScoreDisplay = document.getElementById('high-score');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const restartBtn = document.getElementById('restart-btn');
    
    // Game state
    let gameState = {
        snake: [],
        food: { x: 0, y: 0 },
        score: 0,
        highScore: 0,
        isGameOver: false,
        isPaused: false,
        direction: 'RIGHT',
        nextDirection: 'RIGHT',
        gameLoop: null,
        speed: INITIAL_SPEED
    };
    
    // Initialize game
    function initGame() {
        // Load high score from localStorage
        gameState.highScore = parseInt(localStorage.getItem('snakeHighScore')) || 0;
        highScoreDisplay.textContent = gameState.highScore;
        
        // Reset game state
        gameState.snake = [
            { x: 5, y: 10 },
            { x: 4, y: 10 },
            { x: 3, y: 10 }
        ];
        gameState.direction = 'RIGHT';
        gameState.nextDirection = 'RIGHT';
        gameState.score = 0;
        gameState.isGameOver = false;
        gameState.isPaused = false;
        gameState.speed = INITIAL_SPEED;
        scoreDisplay.textContent = gameState.score;
        
        // Generate initial food
        generateFood();
        
        // Draw initial state
        render();
    }
    
    // Game loop
    function gameLoop() {
        if (gameState.isPaused || gameState.isGameOver) return;
        
        // Move snake
        moveSnake();
        
        // Check collisions
        checkCollisions();
        
        // Render
        render();
        
        // Schedule next frame
        gameState.gameLoop = setTimeout(gameLoop, gameState.speed);
    }
    
    // Snake movement
    function moveSnake() {
        gameState.direction = gameState.nextDirection;
        
        const head = { ...gameState.snake[0] };
        
        switch (gameState.direction) {
            case 'UP':
                head.y -= 1;
                break;
            case 'DOWN':
                head.y += 1;
                break;
            case 'LEFT':
                head.x -= 1;
                break;
            case 'RIGHT':
                head.x += 1;
                break;
        }
        
        // Add new head
        gameState.snake.unshift(head);
        
        // Check if food was eaten
        if (head.x === gameState.food.x && head.y === gameState.food.y) {
            // Increase score
            gameState.score += 10;
            scoreDisplay.textContent = gameState.score;
            
            // Update high score if needed
            if (gameState.score > gameState.highScore) {
                gameState.highScore = gameState.score;
                highScoreDisplay.textContent = gameState.highScore;
                localStorage.setItem('snakeHighScore', gameState.highScore.toString());
            }
            
            // Increase speed
            gameState.speed = Math.max(INITIAL_SPEED - (Math.floor(gameState.score / 50) * SPEED_INCREMENT), 50);
            
            // Generate new food
            generateFood();
        } else {
            // Remove tail if no food was eaten
            gameState.snake.pop();
        }
    }
    
    // Food generation
    function generateFood() {
        let newFoodPosition;
        let isPositionValid = false;
        
        while (!isPositionValid) {
            newFoodPosition = {
                x: Math.floor(Math.random() * GRID_SIZE),
                y: Math.floor(Math.random() * GRID_SIZE)
            };
            
            // Check if food overlaps with snake
            isPositionValid = !gameState.snake.some(segment => 
                segment.x === newFoodPosition.x && segment.y === newFoodPosition.y
            );
        }
        
        gameState.food = newFoodPosition;
    }
    
    // Collision detection
    function checkCollisions() {
        const head = gameState.snake[0];
        
        // Wall collision
        if (
            head.x < 0 || head.x >= GRID_SIZE ||
            head.y < 0 || head.y >= GRID_SIZE
        ) {
            gameOver();
            return;
        }
        
        // Self collision
        for (let i = 1; i < gameState.snake.length; i++) {
            if (head.x === gameState.snake[i].x && head.y === gameState.snake[i].y) {
                gameOver();
                return;
            }
        }
    }
    
    // Game over
    function gameOver() {
        gameState.isGameOver = true;
        clearTimeout(gameState.gameLoop);
        renderGameOver();
    }
    
    // Rendering
    function render() {
        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw snake
        gameState.snake.forEach((segment, index) => {
            ctx.fillStyle = index === 0 ? '#2ecc71' : '#27ae60'; // Head is lighter green
            ctx.fillRect(segment.x * CELL_SIZE, segment.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
            
            // Add border to segments
            ctx.strokeStyle = '#2c3e50';
            ctx.strokeRect(segment.x * CELL_SIZE, segment.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
        });
        
        // Draw food
        ctx.fillStyle = '#e74c3c';
        ctx.beginPath();
        ctx.arc(
            gameState.food.x * CELL_SIZE + CELL_SIZE / 2,
            gameState.food.y * CELL_SIZE + CELL_SIZE / 2,
            CELL_SIZE / 2,
            0,
            Math.PI * 2
        );
        ctx.fill();
    }
    
    function renderGameOver() {
        // Draw semi-transparent overlay
        ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw game over text
        ctx.fillStyle = 'white';
        ctx.font = '30px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('Game Over!', canvas.width / 2, canvas.height / 2 - 20);
        
        ctx.font = '20px Arial';
        ctx.fillText(`Score: ${gameState.score}`, canvas.width / 2, canvas.height / 2 + 20);
    }
    
    // Input handling
    function handleKeyDown(e) {
        if (gameState.isGameOver) return;
        
        switch (e.key) {
            case 'ArrowUp':
            case 'w':
            case 'W':
                if (gameState.direction !== 'DOWN') {
                    gameState.nextDirection = 'UP';
                }
                break;
            case 'ArrowDown':
            case 's':
            case 'S':
                if (gameState.direction !== 'UP') {
                    gameState.nextDirection = 'DOWN';
                }
                break;
            case 'ArrowLeft':
            case 'a':
            case 'A':
                if (gameState.direction !== 'RIGHT') {
                    gameState.nextDirection = 'LEFT';
                }
                break;
            case 'ArrowRight':
            case 'd':
            case 'D':
                if (gameState.direction !== 'LEFT') {
                    gameState.nextDirection = 'RIGHT';
                }
                break;
            case ' ':
                togglePause();
                break;
        }
    }
    
    // Game controls
    function startGame() {
        if (!gameState.isGameOver && !gameState.isPaused) {
            initGame();
        }
        gameState.isPaused = false;
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        gameLoop();
    }
    
    function togglePause() {
        if (gameState.isGameOver) return;
        
        gameState.isPaused = !gameState.isPaused;
        pauseBtn.textContent = gameState.isPaused ? 'Resume' : 'Pause';
        
        if (!gameState.isPaused) {
            gameLoop();
        } else {
            clearTimeout(gameState.gameLoop);
        }
    }
    
    function restartGame() {
        clearTimeout(gameState.gameLoop);
        initGame();
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        pauseBtn.textContent = 'Pause';
        gameState.isPaused = false;
        gameLoop();
    }
    
    // Event listeners
    document.addEventListener('keydown', handleKeyDown);
    startBtn.addEventListener('click', startGame);
    pauseBtn.addEventListener('click', togglePause);
    restartBtn.addEventListener('click', restartGame);
    
    // Initialize UI
    initGame();
});