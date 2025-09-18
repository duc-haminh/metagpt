// script.js
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    const scoreElement = document.getElementById('score');
    const levelElement = document.getElementById('level');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const resetBtn = document.getElementById('reset-btn');

    // Game constants
    const GRID_SIZE = 20;
    const CELL_SIZE = canvas.width / GRID_SIZE;
    const INITIAL_SPEED = 150;
    const SPEED_INCREASE = 5;
    const SCORE_PER_FOOD = 10;
    const LEVEL_UP_SCORE = 50;

    // Game state
    let gameState = 'START';
    let score = 0;
    let level = 1;
    let speed = INITIAL_SPEED;
    let gameLoop;

    // Snake
    let snake = {
        body: [
            {x: 10, y: 10}
        ],
        direction: 'RIGHT',
        nextDirection: 'RIGHT',
        growing: false
    };

    // Food
    let food = {
        x: 0,
        y: 0
    };

    // Initialize game
    function init() {
        generateFood();
        draw();
    }

    // Start game
    function startGame() {
        if (gameState === 'PLAYING') return;
        
        gameState = 'PLAYING';
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        
        gameLoop = setInterval(() => {
            update();
            draw();
        }, speed);
    }

    // Pause game
    function pauseGame() {
        if (gameState === 'PAUSED') {
            gameState = 'PLAYING';
            pauseBtn.textContent = 'Pause';
            gameLoop = setInterval(() => {
                update();
                draw();
            }, speed);
        } else if (gameState === 'PLAYING') {
            gameState = 'PAUSED';
            pauseBtn.textContent = 'Resume';
            clearInterval(gameLoop);
        }
    }

    // Reset game
    function resetGame() {
        clearInterval(gameLoop);
        
        gameState = 'START';
        score = 0;
        level = 1;
        speed = INITIAL_SPEED;
        
        snake = {
            body: [
                {x: 10, y: 10}
            ],
            direction: 'RIGHT',
            nextDirection: 'RIGHT',
            growing: false
        };
        
        generateFood();
        
        scoreElement.textContent = score;
        levelElement.textContent = level;
        startBtn.disabled = false;
        pauseBtn.disabled = true;
        pauseBtn.textContent = 'Pause';
        
        draw();
    }

    // Update game state
    function update() {
        if (gameState !== 'PLAYING') return;
        
        // Update snake direction
        snake.direction = snake.nextDirection;
        
        // Move snake
        const head = {...snake.body[0]};
        
        switch (snake.direction) {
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
        
        // Check collisions
        if (checkCollision(head)) {
            gameOver();
            return;
        }
        
        snake.body.unshift(head);
        
        // Check if snake ate food
        if (head.x === food.x && head.y === food.y) {
            snake.growing = true;
            generateFood();
            increaseScore();
        } else {
            snake.growing = false;
            snake.body.pop();
        }
    }

    // Draw game
    function draw() {
        // Clear canvas
        ctx.fillStyle = '#ecf0f1';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw grid
        ctx.strokeStyle = '#bdc3c7';
        ctx.lineWidth = 0.5;
        for (let i = 0; i < GRID_SIZE; i++) {
            ctx.beginPath();
            ctx.moveTo(i * CELL_SIZE, 0);
            ctx.lineTo(i * CELL_SIZE, canvas.height);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(0, i * CELL_SIZE);
            ctx.lineTo(canvas.width, i * CELL_SIZE);
            ctx.stroke();
        }
        
        // Draw snake
        snake.body.forEach((segment, index) => {
            ctx.fillStyle = index === 0 ? '#2c3e50' : '#3498db';
            ctx.fillRect(segment.x * CELL_SIZE, segment.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
            
            ctx.strokeStyle = '#ecf0f1';
            ctx.strokeRect(segment.x * CELL_SIZE, segment.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
        });
        
        // Draw food
        ctx.fillStyle = '#e74c3c';
        ctx.beginPath();
        const centerX = food.x * CELL_SIZE + CELL_SIZE / 2;
        const centerY = food.y * CELL_SIZE + CELL_SIZE / 2;
        const radius = CELL_SIZE / 2;
        ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Generate food
    function generateFood() {
        let validPosition = false;
        
        while (!validPosition) {
            food.x = Math.floor(Math.random() * GRID_SIZE);
            food.y = Math.floor(Math.random() * GRID_SIZE);
            
            // Check if food is not on snake
            validPosition = true;
            for (const segment of snake.body) {
                if (segment.x === food.x && segment.y === food.y) {
                    validPosition = false;
                    break;
                }
            }
        }
    }

    // Check collisions
    function checkCollision(head) {
        // Wall collision
        if (head.x < 0 || head.x >= GRID_SIZE || head.y < 0 || head.y >= GRID_SIZE) {
            return true;
        }
        
        // Self collision
        for (let i = 1; i < snake.body.length; i++) {
            if (head.x === snake.body[i].x && head.y === snake.body[i].y) {
                return true;
            }
        }
        
        return false;
    }

    // Increase score
    function increaseScore() {
        score += SCORE_PER_FOOD;
        scoreElement.textContent = score;
        
        // Check for level up
        if (score >= level * LEVEL_UP_SCORE) {
            level++;
            levelElement.textContent = level;
            speed = Math.max(50, speed - SPEED_INCREASE);
            
            clearInterval(gameLoop);
            gameLoop = setInterval(() => {
                update();
                draw();
            }, speed);
        }
    }

    // Game over
    function gameOver() {
        gameState = 'GAME_OVER';
        clearInterval(gameLoop);
        
        // Show game over message
        ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        ctx.fillStyle = '#fff';
        ctx.font = '30px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('Game Over', canvas.width / 2, canvas.height / 2 - 30);
        
        ctx.font = '20px Arial';
        ctx.fillText(`Final Score: ${score}`, canvas.width / 2, canvas.height / 2 + 20);
        
        startBtn.disabled = false;
        pauseBtn.disabled = true;
    }

    // Event listeners
    startBtn.addEventListener('click', startGame);
    pauseBtn.addEventListener('click', pauseGame);
    resetBtn.addEventListener('click', resetGame);

    // Keyboard controls
    document.addEventListener('keydown', (e) => {
        if (gameState !== 'PLAYING') return;
        
        switch (e.key) {
            case 'ArrowUp':
            case 'w':
            case 'W':
                if (snake.direction !== 'DOWN') {
                    snake.nextDirection = 'UP';
                }
                break;
            case 'ArrowDown':
            case 's':
            case 'S':
                if (snake.direction !== 'UP') {
                    snake.nextDirection = 'DOWN';
                }
                break;
            case 'ArrowLeft':
            case 'a':
            case 'A':
                if (snake.direction !== 'RIGHT') {
                    snake.nextDirection = 'LEFT';
                }
                break;
            case 'ArrowRight':
            case 'd':
            case 'D':
                if (snake.direction !== 'LEFT') {
                    snake.nextDirection = 'RIGHT';
                }
                break;
            case ' ':
                pauseGame();
                break;
        }
    });

    // Initialize the game
    init();
});