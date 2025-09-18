// script.js
document.addEventListener('DOMContentLoaded', () => {
    // Game constants
    const GRID_SIZE = 20;
    const CELL_SIZE = 20;
    const INITIAL_SPEED = 150;
    const SPEED_INCREMENT = 5;
    
    // Game elements
    const canvas = document.getElementById('game-board');
    const ctx = canvas.getContext('2d');
    const scoreDisplay = document.getElementById('score');
    const finalScoreDisplay = document.getElementById('final-score');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const restartBtn = document.getElementById('restart-btn');
    const gameOverScreen = document.getElementById('game-over-screen');
    const gameOverRestartBtn = document.getElementById('game-over-restart');
    
    // Game variables
    let snake = [];
    let food = {};
    let direction = 'right';
    let nextDirection = 'right';
    let score = 0;
    let gameSpeed = INITIAL_SPEED;
    let gameLoop;
    let gameState = 'start'; // start, running, paused, game-over
    
    // Initialize game board
    function initGameBoard() {
        const size = GRID_SIZE * CELL_SIZE;
        canvas.width = size;
        canvas.height = size;
    }
    
    // Snake class
    class Snake {
        constructor() {
            this.body = [
                {x: 5, y: 10},
                {x: 4, y: 10},
                {x: 3, y: 10}
            ];
            this.direction = 'right';
        }
        
        move() {
            const head = this.getHead();
            let newHead;
            
            switch (this.direction) {
                case 'up':
                    newHead = {x: head.x, y: head.y - 1};
                    break;
                case 'down':
                    newHead = {x: head.x, y: head.y + 1};
                    break;
                case 'left':
                    newHead = {x: head.x - 1, y: head.y};
                    break;
                case 'right':
                    newHead = {x: head.x + 1, y: head.y};
                    break;
            }
            
            this.body.unshift(newHead);
            this.body.pop();
        }
        
        grow() {
            const tail = this.body[this.body.length - 1];
            this.body.push({...tail});
        }
        
        changeDirection(newDirection) {
            const oppositeDirections = {
                'up': 'down',
                'down': 'up',
                'left': 'right',
                'right': 'left'
            };
            
            if (newDirection !== oppositeDirections[this.direction]) {
                this.direction = newDirection;
            }
        }
        
        checkCollision() {
            const head = this.getHead();
            
            // Wall collision
            if (
                head.x < 0 || head.x >= GRID_SIZE ||
                head.y < 0 || head.y >= GRID_SIZE
            ) {
                return true;
            }
            
            // Self collision (skip the head)
            for (let i = 1; i < this.body.length; i++) {
                if (head.x === this.body[i].x && head.y === this.body[i].y) {
                    return true;
                }
            }
            
            return false;
        }
        
        getHead() {
            return this.body[0];
        }
        
        draw() {
            ctx.fillStyle = '#4CAF50';
            this.body.forEach(segment => {
                ctx.fillRect(
                    segment.x * CELL_SIZE, 
                    segment.y * CELL_SIZE, 
                    CELL_SIZE, 
                    CELL_SIZE
                );
                
                // Add some styling to make the snake look better
                ctx.strokeStyle = '#45a049';
                ctx.strokeRect(
                    segment.x * CELL_SIZE, 
                    segment.y * CELL_SIZE, 
                    CELL_SIZE, 
                    CELL_SIZE
                );
            });
            
            // Draw eyes on the head
            const head = this.getHead();
            ctx.fillStyle = 'black';
            const eyeSize = CELL_SIZE / 5;
            
            // Position eyes based on direction
            if (this.direction === 'right') {
                ctx.fillRect(
                    head.x * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    head.y * CELL_SIZE + eyeSize, 
                    eyeSize, 
                    eyeSize
                );
                ctx.fillRect(
                    head.x * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    head.y * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    eyeSize, 
                    eyeSize
                );
            } else if (this.direction === 'left') {
                ctx.fillRect(
                    head.x * CELL_SIZE + eyeSize, 
                    head.y * CELL_SIZE + eyeSize, 
                    eyeSize, 
                    eyeSize
                );
                ctx.fillRect(
                    head.x * CELL_SIZE + eyeSize, 
                    head.y * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    eyeSize, 
                    eyeSize
                );
            } else if (this.direction === 'up') {
                ctx.fillRect(
                    head.x * CELL_SIZE + eyeSize, 
                    head.y * CELL_SIZE + eyeSize, 
                    eyeSize, 
                    eyeSize
                );
                ctx.fillRect(
                    head.x * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    head.y * CELL_SIZE + eyeSize, 
                    eyeSize, 
                    eyeSize
                );
            } else if (this.direction === 'down') {
                ctx.fillRect(
                    head.x * CELL_SIZE + eyeSize, 
                    head.y * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    eyeSize, 
                    eyeSize
                );
                ctx.fillRect(
                    head.x * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    head.y * CELL_SIZE + CELL_SIZE - eyeSize * 2, 
                    eyeSize, 
                    eyeSize
                );
            }
        }
    }
    
    // Food class
    class Food {
        constructor() {
            this.x = 0;
            this.y = 0;
            this.generate();
        }
        
        generate() {
            let validPosition = false;
            
            while (!validPosition) {
                this.x = Math.floor(Math.random() * GRID_SIZE);
                this.y = Math.floor(Math.random() * GRID_SIZE);
                
                // Make sure food doesn't spawn on snake
                validPosition = true;
                snake.body.forEach(segment => {
                    if (segment.x === this.x && segment.y === this.y) {
                        validPosition = false;
                    }
                });
            }
        }
        
        draw() {
            ctx.fillStyle = '#f44336';
            ctx.beginPath();
            ctx.arc(
                this.x * CELL_SIZE + CELL_SIZE / 2,
                this.y * CELL_SIZE + CELL_SIZE / 2,
                CELL_SIZE / 2,
                0,
                Math.PI * 2
            );
            ctx.fill();
            
            // Add some styling to make the food look better
            ctx.fillStyle = '#ff9800';
            ctx.beginPath();
            ctx.arc(
                this.x * CELL_SIZE + CELL_SIZE / 2,
                this.y * CELL_SIZE + CELL_SIZE / 2,
                CELL_SIZE / 4,
                0,
                Math.PI * 2
            );
            ctx.fill();
        }
    }
    
    // Score class
    class Score {
        constructor() {
            this.value = 0;
        }
        
        increase() {
            this.value += 10;
            scoreDisplay.textContent = this.value;
        }
        
        reset() {
            this.value = 0;
            scoreDisplay.textContent = this.value;
        }
        
        draw() {
            // Handled by the DOM element
        }
    }
    
    // Game state management
    function setGameState(newState) {
        gameState = newState;
        
        switch (gameState) {
            case 'start':
                startBtn.disabled = false;
                pauseBtn.disabled = true;
                restartBtn.disabled = true;
                gameOverScreen.classList.add('hidden');
                break;
            case 'running':
                startBtn.disabled = true;
                pauseBtn.disabled = false;
                restartBtn.disabled = false;
                gameOverScreen.classList.add('hidden');
                break;
            case 'paused':
                startBtn.disabled = true;
                pauseBtn.disabled = false;
                restartBtn.disabled = false;
                break;
            case 'game-over':
                startBtn.disabled = true;
                pauseBtn.disabled = true;
                restartBtn.disabled = false;
                finalScoreDisplay.textContent = score;
                gameOverScreen.classList.remove('hidden');
                break;
        }
    }
    
    // Initialize game
    function initGame() {
        snake = new Snake();
        food = new Food();
        score = new Score();
        direction = 'right';
        nextDirection = 'right';
        gameSpeed = INITIAL_SPEED;
        score.reset();
        setGameState('start');
    }
    
    // Start game
    function startGame() {
        if (gameState === 'start' || gameState === 'game-over') {
            initGame();
        }
        setGameState('running');
        gameLoop = setInterval(update, gameSpeed);
    }
    
    // Pause game
    function pauseGame() {
        if (gameState === 'running') {
            clearInterval(gameLoop);
            setGameState('paused');
            pauseBtn.textContent = 'Resume';
        } else if (gameState === 'paused') {
            setGameState('running');
            gameLoop = setInterval(update, gameSpeed);
            pauseBtn.textContent = 'Pause';
        }
    }
    
    // Restart game
    function restartGame() {
        clearInterval(gameLoop);
        initGame();
        startGame();
    }
    
    // Update game state
    function update() {
        // Update snake direction
        snake.changeDirection(direction);
        
        // Move snake
        snake.move();
        
        // Check for collisions
        if (snake.checkCollision()) {
            gameOver();
            return;
        }
        
        // Check for food collision
        const head = snake.getHead();
        if (head.x === food.x && head.y === food.y) {
            snake.grow();
            score.increase();
            food.generate();
            
            // Increase speed as score goes up
            gameSpeed = Math.max(INITIAL_SPEED - (score.value / 10) * SPEED_INCREMENT, 50);
            clearInterval(gameLoop);
            gameLoop = setInterval(update, gameSpeed);
        }
        
        // Render game
        render();
    }
    
    // Render game
    function render() {
        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw grid (optional)
        ctx.strokeStyle = '#e0e0e0';
        ctx.lineWidth = 0.5;
        for (let i = 0; i < GRID_SIZE; i++) {
            // Vertical lines
            ctx.beginPath();
            ctx.moveTo(i * CELL_SIZE, 0);
            ctx.lineTo(i * CELL_SIZE, canvas.height);
            ctx.stroke();
            
            // Horizontal lines
            ctx.beginPath();
            ctx.moveTo(0, i * CELL_SIZE);
            ctx.lineTo(canvas.width, i * CELL_SIZE);
            ctx.stroke();
        }
        
        // Draw food
        food.draw();
        
        // Draw snake
        snake.draw();
    }
    
    // Game over
    function gameOver() {
        clearInterval(gameLoop);
        setGameState('game-over');
    }
    
    // Handle keyboard input
    function handleKeyDown(e) {
        if (gameState !== 'running') return;
        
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
        }
        
        // Update direction at the beginning of the next frame to prevent
        // multiple direction changes in a single frame
        direction = nextDirection;
    }
    
    // Event listeners
    startBtn.addEventListener('click', startGame);
    pauseBtn.addEventListener('click', pauseGame);
    restartBtn.addEventListener('click', restartGame);
    gameOverRestartBtn.addEventListener('click', restartGame);
    document.addEventListener('keydown', handleKeyDown);
    
    // Initialize the game
    initGameBoard();
    initGame();
    render();
});