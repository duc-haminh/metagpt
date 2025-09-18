// script.js
class GameEngine {
    constructor() {
        this.canvas = document.getElementById('game-canvas');
        this.ctx = this.canvas.getContext('2d');
        this.cellSize = 20;
        this.canvas.width = 400;
        this.canvas.height = 400;
        
        this.snake = new Snake(this.cellSize);
        this.foodManager = new FoodManager(this.cellSize);
        this.collisionDetector = new CollisionDetector(this.canvas);
        this.scoreManager = new ScoreManager();
        this.stateManager = new StateManager();
        this.uiController = new UIController();
        this.inputHandler = new InputHandler(this.snake);
        this.difficultyManager = new DifficultyManager();

        this.gameLoop = this.gameLoop.bind(this);
        this.lastUpdate = 0;
        this.init();
    }

    init() {
        this.foodManager.generateNewFood(this.snake.bodySegments);
        this.uiController.updateScoreDisplay(0, this.scoreManager.highScore);
        this.uiController.showWelcome();
        this.inputHandler.registerControls();
    }

    startGame() {
        this.stateManager.setState('PLAYING');
        requestAnimationFrame(this.gameLoop);
    }

    gameLoop(timestamp) {
        if (!this.stateManager.isPlaying()) return;

        const speed = this.difficultyManager.getSpeed(this.scoreManager.currentScore);
        if (timestamp - this.lastUpdate > speed) {
            this.lastUpdate = timestamp;
            
            this.snake.move();
            
            if (this.collisionDetector.checkWallCollision(this.snake.head)) {
                this.handleGameOver();
                return;
            }
            
            if (this.collisionDetector.checkSelfCollision(this.snake.bodySegments)) {
                this.handleGameOver();
                return;
            }

            if (this.collisionDetector.checkFoodCollision(this.snake.head, this.foodManager.currentFoodPosition)) {
                this.snake.grow();
                this.scoreManager.incrementScore();
                this.foodManager.generateNewFood(this.snake.bodySegments);
                this.uiController.animateFoodCollect(this.foodManager.currentFoodPosition);
            }

            this.uiController.updateScoreDisplay(
                this.scoreManager.currentScore, 
                this.scoreManager.highScore
            );
            
            this.draw();
        }
        requestAnimationFrame(this.gameLoop);
    }

    draw() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Draw grid
        this.ctx.strokeStyle = 'rgba(255,255,255,0.1)';
        for (let x = 0; x < this.canvas.width; x += this.cellSize) {
            for (let y = 0; y < this.canvas.height; y += this.cellSize) {
                this.ctx.strokeRect(x, y, this.cellSize, this.cellSize);
            }
        }

        // Draw snake
        this.snake.bodySegments.forEach((segment, index) => {
            this.ctx.fillStyle = `hsl(${120 + index * 2}, 70%, 50%)`;
            this.ctx.fillRect(segment.x, segment.y, this.cellSize - 1, this.cellSize - 1);
        });

        // Draw food
        this.ctx.fillStyle = '#ff0000';
        this.ctx.beginPath();
        this.ctx.arc(
            this.foodManager.currentFoodPosition.x + this.cellSize/2,
            this.foodManager.currentFoodPosition.y + this.cellSize/2,
            this.cellSize/2 - 1,
            0, Math.PI * 2
        );
        this.ctx.fill();
    }

    handleGameOver() {
        this.stateManager.setState('GAME_OVER');
        this.scoreManager.updateHighScore();
        this.uiController.showGameOver(
            this.scoreManager.currentScore,
            this.scoreManager.highScore
        );
    }

    resetGame() {
        this.snake.reset();
        this.scoreManager.resetScore();
        this.foodManager.generateNewFood(this.snake.bodySegments);
        this.difficultyManager.reset();
        this.uiController.updateScoreDisplay(0, this.scoreManager.highScore);
    }
}

class Snake {
    constructor(cellSize) {
        this.cellSize = cellSize;
        this.reset();
    }

    reset() {
        this.bodySegments = [
            {x: 3 * this.cellSize, y: 3 * this.cellSize}
        ];
        this.currentDirection = 'right';
        this.nextDirection = 'right';
    }

    move() {
        this.currentDirection = this.nextDirection;
        const head = {...this.bodySegments[0]};

        switch(this.currentDirection) {
            case 'up': head.y -= this.cellSize; break;
            case 'down': head.y += this.cellSize; break;
            case 'left': head.x -= this.cellSize; break;
            case 'right': head.x += this.cellSize; break;
        }

        this.bodySegments.unshift(head);
        this.bodySegments.pop();
    }

    changeDirection(newDir) {
        const oppositeDirs = {
            up: 'down', down: 'up',
            left: 'right', right: 'left'
        };
        if (newDir !== oppositeDirs[this.currentDirection]) {
            this.nextDirection = newDir;
        }
    }

    grow() {
        const tail = {...this.bodySegments[this.bodySegments.length - 1]};
        this.bodySegments.push(tail);
    }

    get head() {
        return this.bodySegments[0];
    }
}

class FoodManager {
    constructor(cellSize) {
        this.cellSize = cellSize;
        this.currentFoodPosition = {x: 0, y: 0};
    }

    generateNewFood(snakeBody) {
        const maxPos = 400 / this.cellSize - 1;
        let newFood;
        do {
            newFood = {
                x: Math.floor(Math.random() * maxPos) * this.cellSize,
                y: Math.floor(Math.random() * maxPos) * this.cellSize
            };
        } while (snakeBody.some(segment => 
            segment.x === newFood.x && segment.y === newFood.y
        ));
        this.currentFoodPosition = newFood;
    }
}

class CollisionDetector {
    constructor(canvas) {
        this.canvas = canvas;
    }

    checkWallCollision(position) {
        return position.x < 0 || position.x >= this.canvas.width ||
               position.y < 0 || position.y >= this.canvas.height;
    }

    checkSelfCollision(segments) {
        const head = segments[0];
        return segments.slice(1).some(segment => 
            segment.x === head.x && segment.y === head.y
        );
    }

    checkFoodCollision(snakeHead, foodPos) {
        return snakeHead.x === foodPos.x && snakeHead.y === foodPos.y;
    }
}

class ScoreManager {
    constructor() {
        this.currentScore = 0;
        this.highScore = localStorage.getItem('snakeHighScore') || 0;
    }

    incrementScore() {
        this.currentScore += 10;
    }

    resetScore() {
        this.currentScore = 0;
    }

    updateHighScore() {
        if (this.currentScore > this.highScore) {
            this.highScore = this.currentScore;
            localStorage.setItem('snakeHighScore', this.highScore);
        }
    }
}

class StateManager {
    constructor() {
        this.states = ['START', 'PLAYING', 'PAUSED', 'GAME_OVER'];
        this.currentState = 'START';
    }

    setState(newState) {
        if (this.states.includes(newState)) {
            this.currentState = newState;
        }
    }

    isPlaying() {
        return this.currentState === 'PLAYING';
    }
}

class UIController {
    constructor() {
        this.scoreDisplay = document.getElementById('score-display');
        this.welcomeOverlay = document.getElementById('welcome-overlay');
        this.pauseOverlay = document.getElementById('pause-overlay');
        this.gameoverOverlay = document.getElementById('gameover-overlay');
        this.finalScoreElement = document.getElementById('final-score');
    }

    updateScoreDisplay(current, high) {
        this.scoreDisplay.textContent = `Score: ${current} | High: ${high}`;
        this.scoreDisplay.classList.add('score-update');
        setTimeout(() => 
            this.scoreDisplay.classList.remove('score-update'), 200);
    }

    showWelcome() {
        this.welcomeOverlay.classList.remove('hidden');
    }

    showGameOver(current, high) {
        this.finalScoreElement.innerHTML = `
            Score: ${current}<br>
            High Score: ${high}
        `;
        this.gameoverOverlay.classList.remove('hidden');
    }

    togglePauseOverlay(show) {
        this.pauseOverlay.classList.toggle('hidden', !show);
    }

    animateFoodCollect(position) {
        const particles = document.createElement('div');
        particles.style.left = `${position.x + 10}px`;
        particles.style.top = `${position.y + 10}px`;
        particles.className = 'food-particle';
        document.querySelector('.game-container').appendChild(particles);
        setTimeout(() => particles.remove(), 500);
    }
}

class InputHandler {
    constructor(snake) {
        this.snake = snake;
        this.registerKeyboard();
        this.registerMobile();
    }

    registerKeyboard() {
        document.addEventListener('keydown', (e) => {
            const dirMap = {
                'ArrowUp': 'up', 'KeyW': 'up',
                'ArrowDown': 'down', 'KeyS': 'down',
                'ArrowLeft': 'left', 'KeyA': 'left',
                'ArrowRight': 'right', 'KeyD': 'right',
                'Escape': 'pause'
            };
            if (dirMap[e.code]) {
                e.preventDefault();
                gameEngine.stateManager.setState('PLAYING');
                this.snake.changeDirection(dirMap[e.code]);
            }
            if (e.code === 'Space') {
                gameEngine.stateManager.setState(
                    gameEngine.stateManager.currentState === 'PAUSED' 
                        ? 'PLAYING' 
                        : 'PAUSED'
                );
            }
        });
    }

    registerMobile() {
        document.querySelectorAll('.dir-btn').forEach(btn => {
            btn.addEventListener('touchstart', (e) => {
                e.preventDefault();
                const dir = btn.textContent === '↑' ? 'up' :
                           btn.textContent === '←' ? 'left' :
                           btn.textContent === '↓' ? 'down' : 'right';
                this.snake.changeDirection(dir);
            });
        });
    }

    registerControls() {
        document.getElementById('start-btn').addEventListener('click', () => {
            gameEngine.startGame();
            gameEngine.stateManager.setState('PLAYING');
        });
        document.getElementById('restart-btn').addEventListener('click', () => {
            gameEngine.resetGame();
            gameEngine.stateManager.setState('PLAYING');
        });
        document.getElementById('resume-btn').addEventListener('click', () => {
            gameEngine.stateManager.setState('PLAYING');
        });
    }
}

class DifficultyManager {
    constructor() {
        this.baseSpeed = 200;
    }

    getSpeed(score) {
        return Math.max(50, this.baseSpeed - Math.floor(score / 10) * 15);
    }

    reset() {
        this.baseSpeed = 200;
    }
}

// Initialize Game
const gameEngine = new GameEngine();