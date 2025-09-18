// script.js
class Game {
    constructor() {
        this.gameState = {
            isRunning: false,
            isPaused: false,
            score: 0,
            gridSize: { width: 20, height: 20 },
            speed: 150,
            baseSpeed: 150,
            speedIncrease: 5
        };
        
        this.snake = new Snake(this.gameState.gridSize);
        this.food = new Food(this.gameState.gridSize, this.snake);
        this.ui = new UI();
        
        this.gameLoop = null;
        this.setupEventListeners();
    }
    
    startGame() {
        if (!this.gameState.isRunning) {
            this.gameState.isRunning = true;
            this.gameState.isPaused = false;
            this.gameState.score = 0;
            this.gameState.speed = this.gameState.baseSpeed;
            
            this.snake.reset();
            this.food.generate();
            this.ui.updateScore(this.gameState.score);
            this.ui.hideGameOver();
            
            this.gameLoop = setInterval(() => this.updateGame(), this.gameState.speed);
            
            document.getElementById('start-btn').disabled = true;
            document.getElementById('pause-btn').disabled = false;
        }
    }
    
    pauseGame() {
        if (this.gameState.isRunning && !this.gameState.isPaused) {
            clearInterval(this.gameLoop);
            this.gameState.isPaused = true;
            document.getElementById('pause-btn').textContent = 'Resume';
        } else if (this.gameState.isRunning && this.gameState.isPaused) {
            this.gameLoop = setInterval(() => this.updateGame(), this.gameState.speed);
            this.gameState.isPaused = false;
            document.getElementById('pause-btn').textContent = 'Pause';
        }
    }
    
    endGame() {
        clearInterval(this.gameLoop);
        this.gameState.isRunning = false;
        this.ui.showGameOver(this.gameState.score);
        
        document.getElementById('start-btn').disabled = false;
        document.getElementById('pause-btn').disabled = true;
        document.getElementById('pause-btn').textContent = 'Pause';
    }
    
    updateGame() {
        this.snake.move();
        
        if (this.snake.checkCollision()) {
            this.endGame();
            return;
        }
        
        if (this.checkFoodCollision()) {
            this.snake.grow();
            this.food.generate();
            this.gameState.score += 10;
            this.ui.updateScore(this.gameState.score);
            
            // Increase speed as score increases
            this.gameState.speed = Math.max(
                this.gameState.baseSpeed - (Math.floor(this.gameState.score / 50) * this.gameState.speedIncrease),
                50
            );
            
            clearInterval(this.gameLoop);
            this.gameLoop = setInterval(() => this.updateGame(), this.gameState.speed);
        }
        
        this.render();
    }
    
    checkFoodCollision() {
        const head = this.snake.body[0];
        return head.x === this.food.position.x && head.y === this.food.position.y;
    }
    
    render() {
        const gameBoard = document.getElementById('game-board');
        gameBoard.innerHTML = '';
        
        // Create cells
        for (let y = 0; y < this.gameState.gridSize.height; y++) {
            for (let x = 0; x < this.gameState.gridSize.width; x++) {
                const cell = document.createElement('div');
                cell.className = 'cell';
                cell.style.gridColumn = x + 1;
                cell.style.gridRow = y + 1;
                gameBoard.appendChild(cell);
            }
        }
        
        // Draw snake
        this.snake.body.forEach((segment, index) => {
            const snakeElement = document.createElement('div');
            snakeElement.className = 'cell snake';
            snakeElement.style.gridColumn = segment.x + 1;
            snakeElement.style.gridRow = segment.y + 1;
            gameBoard.appendChild(snakeElement);
        });
        
        // Draw food
        const foodElement = document.createElement('div');
        foodElement.className = 'cell food';
        foodElement.style.gridColumn = this.food.position.x + 1;
        foodElement.style.gridRow = this.food.position.y + 1;
        gameBoard.appendChild(foodElement);
    }
    
    setupEventListeners() {
        document.getElementById('start-btn').addEventListener('click', () => this.startGame());
        document.getElementById('pause-btn').addEventListener('click', () => this.pauseGame());
        document.getElementById('restart-btn').addEventListener('click', () => this.startGame());
        
        document.addEventListener('keydown', (e) => {
            if (!this.gameState.isRunning || this.gameState.isPaused) return;
            
            switch(e.key) {
                case 'ArrowUp':
                case 'w':
                case 'W':
                    this.snake.changeDirection('UP');
                    break;
                case 'ArrowDown':
                case 's':
                case 'S':
                    this.snake.changeDirection('DOWN');
                    break;
                case 'ArrowLeft':
                case 'a':
                case 'A':
                    this.snake.changeDirection('LEFT');
                    break;
                case 'ArrowRight':
                case 'd':
                case 'D':
                    this.snake.changeDirection('RIGHT');
                    break;
            }
        });
    }
}

class Snake {
    constructor(gridSize) {
        this.gridSize = gridSize;
        this.reset();
    }
    
    reset() {
        this.body = [
            { x: 10, y: 10 },
            { x: 10, y: 11 },
            { x: 10, y: 12 }
        ];
        this.direction = 'UP';
        this.nextDirection = 'UP';
    }
    
    move() {
        this.direction = this.nextDirection;
        const head = { ...this.body[0] };
        
        switch(this.direction) {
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
        
        this.body.unshift(head);
        this.body.pop();
    }
    
    changeDirection(newDirection) {
        // Prevent reversing direction
        if (
            (this.direction === 'UP' && newDirection === 'DOWN') ||
            (this.direction === 'DOWN' && newDirection === 'UP') ||
            (this.direction === 'LEFT' && newDirection === 'RIGHT') ||
            (this.direction === 'RIGHT' && newDirection === 'LEFT')
        ) {
            return;
        }
        
        this.nextDirection = newDirection;
    }
    
    grow() {
        const tail = { ...this.body[this.body.length - 1] };
        this.body.push(tail);
    }
    
    checkCollision() {
        const head = this.body[0];
        
        // Check wall collision
        if (
            head.x < 0 ||
            head.x >= this.gridSize.width ||
            head.y < 0 ||
            head.y >= this.gridSize.height
        ) {
            return true;
        }
        
        // Check self collision (skip the head)
        for (let i = 1; i < this.body.length; i++) {
            if (head.x === this.body[i].x && head.y === this.body[i].y) {
                return true;
            }
        }
        
        return false;
    }
}

class Food {
    constructor(gridSize, snake) {
        this.gridSize = gridSize;
        this.snake = snake;
        this.position = { x: 0, y: 0 };
    }
    
    generate() {
        let newPosition;
        let isPositionValid = false;
        
        while (!isPositionValid) {
            newPosition = {
                x: Math.floor(Math.random() * this.gridSize.width),
                y: Math.floor(Math.random() * this.gridSize.height)
            };
            
            isPositionValid = true;
            
            // Check if position overlaps with snake
            for (const segment of this.snake.body) {
                if (segment.x === newPosition.x && segment.y === newPosition.y) {
                    isPositionValid = false;
                    break;
                }
            }
        }
        
        this.position = newPosition;
    }
}

class UI {
    updateScore(score) {
        document.querySelector('.score').textContent = `Score: ${score}`;
    }
    
    showGameOver(score) {
        const gameOver = document.getElementById('game-over');
        document.getElementById('final-score').textContent = score;
        gameOver.style.display = 'flex';
    }
    
    hideGameOver() {
        const gameOver = document.getElementById('game-over');
        gameOver.style.display = 'none';
    }
}

// Initialize the game when the page loads
window.onload = () => {
    new Game();
};