// script.js
document.addEventListener('DOMContentLoaded', () => {
    // Game constants
    const GRID_SIZE = 20;
    const CELL_SIZE = 20;
    const INITIAL_SPEED = 150;
    const SPEED_INCREMENT = 5;

    // Game elements
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    const currentScoreElement = document.getElementById('current-score');
    const highScoreElement = document.getElementById('high-score');
    const startButton = document.getElementById('start-button');
    const pauseButton = document.getElementById('pause-button');
    const restartButton = document.getElementById('restart-button');
    const gameOverElement = document.getElementById('game-over');

    // Game state
    let gameState = 'idle'; // 'idle', 'running', 'paused', 'gameOver'
    let gameLoop;
    let lastRenderTime = 0;
    let speed = INITIAL_SPEED;

    // Game components
    const snake = {
        body: [],
        direction: 'right',
        nextDirection: 'right',
        speed: INITIAL_SPEED,
        
        initialize: function() {
            this.body = [
                {x: 10, y: 10},
                {x: 9, y: 10},
                {x: 8, y: 10}
            ];
            this.direction = 'right';
            this.nextDirection = 'right';
            this.speed = INITIAL_SPEED;
        },
        
        move: function() {
            // Update direction
            this.direction = this.nextDirection;
            
            // Get head position
            const head = {x: this.body[0].x, y: this.body[0].y};
            
            // Calculate new head position based on direction
            switch (this.direction) {
                case 'up':
                    head.y -= 1;
                    break;
                case 'down':
                    head.y += 1;
                    break;
                case 'left':
                    head.x -= 1;
                    break;
                case 'right':
                    head.x += 1;
                    break;
            }
            
            // Add new head to beginning of body
            this.body.unshift(head);
            
            // Remove tail unless we're growing
            if (!this.growing) {
                this.body.pop();
            } else {
                this.growing = false;
            }
        },
        
        grow: function() {
            this.growing = true;
        },
        
        checkCollision: function() {
            const head = this.body[0];
            
            // Check wall collision
            if (
                head.x < 0 || 
                head.x >= GRID_SIZE || 
                head.y < 0 || 
                head.y >= GRID_SIZE
            ) {
                return 'wall';
            }
            
            // Check self collision (skip the head)
            for (let i = 1; i < this.body.length; i++) {
                if (head.x === this.body[i].x && head.y === this.body[i].y) {
                    return 'self';
                }
            }
            
            return false;
        },
        
        draw: function() {
            ctx.fillStyle = '#2c3e50';
            this.body.forEach((segment, index) => {
                // Make head slightly darker
                if (index === 0) {
                    ctx.fillStyle = '#1a252f';
                } else {
                    ctx.fillStyle = '#2c3e50';
                }
                ctx.fillRect(
                    segment.x * CELL_SIZE, 
                    segment.y * CELL_SIZE, 
                    CELL_SIZE, 
                    CELL_SIZE
                );
                
                // Add border to segments
                ctx.strokeStyle = '#ecf0f1';
                ctx.strokeRect(
                    segment.x * CELL_SIZE, 
                    segment.y * CELL_SIZE, 
                    CELL_SIZE, 
                    CELL_SIZE
                );
            });
        }
    };
    
    const food = {
        position: {x: 0, y: 0},
        
        generate: function() {
            let newPosition;
            let isValidPosition = false;
            
            while (!isValidPosition) {
                newPosition = {
                    x: Math.floor(Math.random() * GRID_SIZE),
                    y: Math.floor(Math.random() * GRID_SIZE)
                };
                
                // Check if position is not occupied by snake
                isValidPosition = true;
                for (const segment of snake.body) {
                    if (segment.x === newPosition.x && segment.y === newPosition.y) {
                        isValidPosition = false;
                        break;
                    }
                }
            }
            
            this.position = newPosition;
        },
        
        draw: function() {
            ctx.fillStyle = '#e74c3c';
            ctx.fillRect(
                this.position.x * CELL_SIZE, 
                this.position.y * CELL_SIZE, 
                CELL_SIZE, 
                CELL_SIZE
            );
            
            // Add border to food
            ctx.strokeStyle = '#c0392b';
            ctx.strokeRect(
                this.position.x * CELL_SIZE, 
                this.position.y * CELL_SIZE, 
                CELL_SIZE, 
                CELL_SIZE
            );
        }
    };
    
    const score = {
        currentScore: 0,
        highScore: 0,
        
        increment: function() {
            this.currentScore += 10;
            if (this.currentScore > this.highScore) {
                this.highScore = this.currentScore;
            }
            this.display();
        },
        
        reset: function() {
            this.currentScore = 0;
            this.display();
        },
        
        display: function() {
            currentScoreElement.textContent = this.currentScore;
            highScoreElement.textContent = this.highScore;
        }
    };
    
    // Game functions
    function initializeGame() {
        snake.initialize();
        food.generate();
        score.reset();
        speed = INITIAL_SPEED;
        gameState = 'running';
        gameOverElement.classList.add('hidden');
    }
    
    function update() {
        snake.move();
        
        // Check for collisions
        const collision = snake.checkCollision();
        if (collision) {
            gameOver();
            return;
        }
        
        // Check if snake ate food
        const head = snake.body[0];
        if (head.x === food.position.x && head.y === food.position.y) {
            snake.grow();
            score.increment();
            food.generate();
            
            // Increase speed as score increases
            speed = Math.max(INITIAL_SPEED - (score.currentScore / 10) * SPEED_INCREMENT, 50);
        }
    }
    
    function render() {
        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw grid
        ctx.strokeStyle = '#bdc3c7';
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
        
        // Draw game elements
        food.draw();
        snake.draw();
    }
    
    function gameLoop(currentTime) {
        if (gameState !== 'running') return;
        
        window.requestAnimationFrame(gameLoop);
        
        const secondsSinceLastRender = (currentTime - lastRenderTime) / 1000;
        if (secondsSinceLastRender < 1 / (1000 / speed)) return;
        
        lastRenderTime = currentTime;
        
        update();
        render();
    }
    
    function startGame() {
        initializeGame();
        lastRenderTime = 0;
        window.requestAnimationFrame(gameLoop);
    }
    
    function pauseGame() {
        if (gameState === 'running') {
            gameState = 'paused';
            pauseButton.textContent = 'Resume';
        } else if (gameState === 'paused') {
            gameState = 'running';
            pauseButton.textContent = 'Pause';
            window.requestAnimationFrame(gameLoop);
        }
    }
    
    function gameOver() {
        gameState = 'gameOver';
        gameOverElement.classList.remove('hidden');
    }
    
    // Event listeners
    startButton.addEventListener('click', startGame);
    pauseButton.addEventListener('click', pauseGame);
    restartButton.addEventListener('click', startGame);
    
    document.addEventListener('keydown', (e) => {
        if (gameState !== 'running') return;
        
        // Prevent reversing direction
        switch (e.key) {
            case 'ArrowUp':
            case 'w':
            case 'W':
                if (snake.direction !== 'down') snake.nextDirection = 'up';
                break;
            case 'ArrowDown':
            case 's':
            case 'S':
                if (snake.direction !== 'up') snake.nextDirection = 'down';
                break;
            case 'ArrowLeft':
            case 'a':
            case 'A':
                if (snake.direction !== 'right') snake.nextDirection = 'left';
                break;
            case 'ArrowRight':
            case 'd':
            case 'D':
                if (snake.direction !== 'left') snake.nextDirection = 'right';
                break;
            case ' ':
                pauseGame();
                break;
        }
    });
    
    // Initialize display
    score.display();
});