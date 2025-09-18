// script.js
class GameEngine {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.gridSize = 20;
        this.canvas.width = this.canvas.height = 600;
        
        this.gameState = {
            score: 0,
            snakePositions: [],
            foodPosition: null,
            currentState: 'PAUSED'
        };
        
        this.snake = new Snake(this.gridSize);
        this.food = new Food(this.gridSize);
        this.collisionSystem = new CollisionSystem(this.gridSize);
        this.inputHandler = new InputHandler();
        this.uiManager = new UIManager();
        this.highScoreManager = new HighScoreManager();
        
        this.frameInterval = 150;
        this.lastFrameTime = 0;
        this.accumulatedTime = 0;
        this.isRunning = false;
        
        this.init();
    }

    init() {
        this.canvas.addEventListener('touchstart', e => this.inputHandler.handleTouchStart(e));
        this.canvas.addEventListener('touchend', e => this.inputHandler.handleTouchEnd(e));
        document.addEventListener('keydown', e => this.inputHandler.handleKeyboard(e));
        
        this.highScoreManager.load();
        this.uiManager.updateScore(0, this.highScoreManager.highScore);
        this.startGame();
    }

    startGame() {
        this.gameState = {
            score: 0,
            snakePositions: [{x: 10, y: 10}],
            foodPosition: this.food.spawn(this.gameState.snakePositions),
            currentState: 'RUNNING'
        };
        this.snake.reset();
        this.frameInterval = 150;
        this.isRunning = true;
        this.gameLoop(performance.now());
        this.uiManager.toggleOverlay(this.gameState);
    }

    gameLoop(currentTime) {
        if (!this.isRunning) return;
        
        const deltaTime = currentTime - this.lastFrameTime;
        this.lastFrameTime = currentTime;
        this.accumulatedTime += deltaTime;

        while (this.accumulatedTime >= this.frameInterval) {
            this.update();
            this.accumulatedTime -= this.frameInterval;
        }

        this.render();
        requestAnimationFrame(t => this.gameLoop(t));
    }

    update() {
        const direction = this.inputHandler.getDirection();
        this.snake.changeDirection(direction);
        this.snake.move();
        
        const collision = this.collisionSystem.detectAll(
            this.snake.body[0],
            this.snake.body.slice(1),
            this.gameState.foodPosition
        );

        if (collision === 'WALL' || collision === 'SELF') {
            this.gameState.currentState = 'GAME_OVER';
            this.highScoreManager.save(this.gameState.score);
            this.isRunning = false;
            this.uiManager.toggleOverlay(this.gameState);
            return;
        }

        if (collision === 'FOOD') {
            this.gameState.score += 10;
            this.snake.grow();
            this.gameState.foodPosition = this.food.spawn(this.snake.body);
            this.frameInterval = Math.max(50, 150 - this.gameState.score);
            this.uiManager.updateScore(this.gameState.score, this.highScoreManager.highScore);
        }
    }

    render() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Draw grid
        this.ctx.strokeStyle = '#333';
        for (let i = 0; i < this.gridSize; i++) {
            this.ctx.beginPath();
            this.ctx.moveTo(i * 30, 0);
            this.ctx.lineTo(i * 30, 600);
            this.ctx.stroke();
            this.ctx.beginPath();
            this.ctx.moveTo(0, i * 30);
            this.ctx.lineTo(600, i * 30);
            this.ctx.stroke();
        }

        // Draw snake
        this.ctx.fillStyle = '#4CAF50';
        this.gameState.snakePositions.forEach((pos, index) => {
            this.ctx.beginPath();
            this.ctx.roundRect(pos.x * 30, pos.y * 30, 28, 28, 8);
            index === 0 ? this.ctx.fillStyle = '#45a049' : this.ctx.fillStyle = '#4CAF50';
            this.ctx.fill();
        });

        // Draw food
        this.ctx.fillStyle = '#ff4444';
        this.ctx.beginPath();
        this.ctx.arc(
            this.gameState.foodPosition.x * 30 + 15,
            this.gameState.foodPosition.y * 30 + 15,
            12, 0, Math.PI * 2
        );
        this.ctx.fill();
    }
}

class Snake {
    constructor(gridSize) {
        this.gridSize = gridSize;
        this.reset();
    }

    reset() {
        this.body = [{x: 10, y: 10}];
        this.direction = 'RIGHT';
        this.pendingGrowth = 0;
    }

    changeDirection(newDir) {
        const oppositeDirs = {
            'UP': 'DOWN', 'DOWN': 'UP',
            'LEFT': 'RIGHT', 'RIGHT': 'LEFT'
        };
        if (newDir && newDir !== oppositeDirs[this.direction]) {
            this.direction = newDir;
        }
    }

    move() {
        const head = {...this.body[0]};
        switch(this.direction) {
            case 'UP': head.y--; break;
            case 'DOWN': head.y++; break;
            case 'LEFT': head.x--; break;
            case 'RIGHT': head.x++; break;
        }
        this.body.unshift(head);
        if (this.pendingGrowth > 0) {
            this.pendingGrowth--;
        } else {
            this.body.pop();
        }
    }

    grow() {
        this.pendingGrowth += 2;
    }
}

class Food {
    constructor(gridSize) {
        this.gridSize = gridSize;
    }

    spawn(snakeBody) {
        let newPos;
        do {
            newPos = {
                x: Math.floor(Math.random() * this.gridSize),
                y: Math.floor(Math.random() * this.gridSize)
            };
        } while (snakeBody.some(segment => 
            segment.x === newPos.x && segment.y === newPos.y
        ));
        return newPos;
    }
}

class CollisionSystem {
    constructor(gridSize) {
        this.gridSize = gridSize;
    }

    detectAll(head, body, food) {
        if (this.checkWallCollision(head)) return 'WALL';
        if (this.checkSelfCollision(head, body)) return 'SELF';
        if (this.checkFoodCollision(head, food)) return 'FOOD';
        return 'NONE';
    }

    checkWallCollision(pos) {
        return pos.x < 0 || pos.x >= this.gridSize ||
               pos.y < 0 || pos.y >= this.gridSize;
    }

    checkSelfCollision(head, body) {
        return body.some(segment => 
            segment.x === head.x && segment.y === head.y
        );
    }

    checkFoodCollision(head, food) {
        return head.x === food.x && head.y === food.y;
    }
}

class InputHandler {
    constructor() {
        this.directionQueue = [];
        this.touchStart = null;
    }

    handleKeyboard(e) {
        const dirMap = {
            'ArrowUp': 'UP', 'KeyW': 'UP',
            'ArrowDown': 'DOWN', 'KeyS': 'DOWN',
            'ArrowLeft': 'LEFT', 'KeyA': 'LEFT',
            'ArrowRight': 'RIGHT', 'KeyD': 'RIGHT'
        };
        if (dirMap[e.code]) {
            e.preventDefault();
            this.directionQueue.push(dirMap[e.code]);
        }
    }

    handleTouchStart(e) {
        this.touchStart = {
            x: e.touches[0].clientX,
            y: e.touches[0].clientY
        };
    }

    handleTouchEnd(e) {
        if (!this.touchStart) return;
        
        const touchEnd = {
            x: e.changedTouches[0].clientX,
            y: e.changedTouches[0].clientY
        };
        
        const dx = touchEnd.x - this.touchStart.x;
        const dy = touchEnd.y - this.touchStart.y;
        
        if (Math.abs(dx) > 30 || Math.abs(dy) > 30) {
            if (Math.abs(dx) > Math.abs(dy)) {
                this.directionQueue.push(dx > 0 ? 'RIGHT' : 'LEFT');
            } else {
                this.directionQueue.push(dy > 0 ? 'DOWN' : 'UP');
            }
        }
        this.touchStart = null;
    }

    getDirection() {
        return this.directionQueue.shift() || null;
    }
}

class UIManager {
    updateScore(current, high) {
        document.getElementById('score').textContent = current;
        document.getElementById('highScore').textContent = high;
        if (current > high) {
            document.getElementById('highScore').textContent = current;
        }
    }

    toggleOverlay(state) {
        document.getElementById('pauseOverlay').style.display = 
            state.currentState === 'PAUSED' ? 'flex' : 'none';
        document.getElementById('gameOverOverlay').style.display = 
            state.currentState === 'GAME_OVER' ? 'flex' : 'none';
        document.getElementById('finalScore').textContent = state.score;
    }
}

class HighScoreManager {
    constructor() {
        this.highScore = 0;
    }

    load() {
        this.highScore = parseInt(localStorage.getItem('snakeHighScore')) || 0;
    }

    save(score) {
        if (score > this.highScore) {
            this.highScore = score;
            localStorage.setItem('snakeHighScore', score);
        }
    }
}

// Initialize game
const gameEngine = new GameEngine();