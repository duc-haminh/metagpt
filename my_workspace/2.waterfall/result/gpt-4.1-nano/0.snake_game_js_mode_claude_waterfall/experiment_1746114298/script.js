// script.js

// DataModel: manages game data
class DataModel {
    constructor(gridSize) {
        this.gridSize = gridSize; // number of cells per row/column
        this.reset();
    }

    reset() {
        this.snakeSegments = [{x: Math.floor(this.gridSize/2), y: Math.floor(this.gridSize/2)}];
        this.direction = {x: 0, y: -1}; // initial direction: up
        this.foodPosition = this.generateFood();
        this.score = 0;
        this.gameState = 'start'; // 'start', 'playing', 'paused', 'gameOver'
        this.difficultyLevel = 1; // can be used to increase speed
        this.speed = 200; // milliseconds per move, decreases as difficulty increases
    }

    generateFood() {
        let position;
        do {
            position = {
                x: Math.floor(Math.random() * this.gridSize),
                y: Math.floor(Math.random() * this.gridSize)
            };
        } while (this.isSnake(position));
        return position;
    }

    isSnake(position) {
        return this.snakeSegments.some(segment => segment.x === position.x && segment.y === position.y);
    }

    updateSnake() {
        const head = this.snakeSegments[0];
        const newHead = {
            x: head.x + this.direction.x,
            y: head.y + this.direction.y
        };
        this.snakeSegments.unshift(newHead);
        // Check if food eaten
        if (newHead.x === this.foodPosition.x && newHead.y === this.foodPosition.y) {
            this.score++;
            this.generateFood();
            // Increase difficulty every 5 points
            if (this.score % 5 === 0) {
                this.increaseDifficulty();
            }
        } else {
            this.snakeSegments.pop(); // remove tail if no food eaten
        }
    }

    checkCollisions() {
        const head = this.snakeSegments[0];
        // Wall collision
        if (head.x < 0 || head.x >= this.gridSize || head.y < 0 || head.y >= this.gridSize) {
            return true;
        }
        // Self collision
        for (let i = 1; i < this.snakeSegments.length; i++) {
            const segment = this.snakeSegments[i];
            if (segment.x === head.x && segment.y === head.y) {
                return true;
            }
        }
        return false;
    }

    increaseDifficulty() {
        this.difficultyLevel++;
        this.speed = Math.max(50, this.speed - 20); // cap at 50ms
    }
}

// Renderer: handles drawing on canvas
class Renderer {
    constructor(canvas, gridSize) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.gridSize = gridSize;
        this.cellSize = 0;
        this.initialize();
    }

    initialize() {
        this.resize();
        window.addEventListener('resize', () => this.resize());
    }

    resize() {
        const size = Math.min(this.canvas.parentElement.clientWidth, this.canvas.parentElement.clientHeight);
        this.canvas.width = size;
        this.canvas.height = size;
        this.cellSize = size / this.gridSize;
        this.clearCanvas();
    }

    clearCanvas() {
        this.ctx.fillStyle = '#000';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    }

    render(dataModel) {
        this.clearCanvas();
        this.drawFood(dataModel.foodPosition);
        this.drawSnake(dataModel.snakeSegments);
    }

    drawSnake(snakeSegments) {
        this.ctx.fillStyle = '#0f0';
        for (const segment of snakeSegments) {
            this.drawCell(segment.x, segment.y);
        }
    }

    drawFood(position) {
        this.ctx.fillStyle = '#f00';
        this.drawCell(position.x, position.y);
    }

    drawCell(x, y) {
        this.ctx.fillRect(x * this.cellSize, y * this.cellSize, this.cellSize, this.cellSize);
    }
}

// InputHandler: manages keyboard input
class InputHandler {
    constructor() {
        this.listeners = [];
        this.initialize();
    }

    initialize() {
        window.addEventListener('keydown', (e) => this.onKeyDown(e));
    }

    onKeyDown(e) {
        const key = e.key;
        let direction = null;
        if (key === 'ArrowUp' || key === 'w' || key === 'W') {
            direction = {x: 0, y: -1};
        } else if (key === 'ArrowDown' || key === 's' || key === 'S') {
            direction = {x: 0, y: 1};
        } else if (key === 'ArrowLeft' || key === 'a' || key === 'A') {
            direction = {x: -1, y: 0};
        } else if (key === 'ArrowRight' || key === 'd' || key === 'D') {
            direction = {x: 1, y: 0};
        }
        if (direction && this.listeners.length > 0) {
            this.listeners.forEach(callback => callback(direction));
        }
    }

    bind(callback) {
        this.listeners.push(callback);
    }
}

// UIController: manages UI elements
class UIController {
    constructor() {
        this.startBtn = document.getElementById('startBtn');
        this.pauseBtn = document.getElementById('pauseBtn');
        this.restartBtn = document.getElementById('restartBtn');
        this.overlay = document.getElementById('overlay');
        this.overlayMessage = document.getElementById('overlay-message');
        this.overlayRestartBtn = document.getElementById('overlay-restart');
        this.scoreBoard = document.getElementById('score-board');

        this.bindControls();
    }

    bindControls() {
        this.startBtn.addEventListener('click', () => {
            if (this.onStart) this.onStart();
        });
        this.pauseBtn.addEventListener('click', () => {
            if (this.onPause) this.onPause();
        });
        this.restartBtn.addEventListener('click', () => {
            if (this.onRestart) this.onRestart();
        });
        this.overlayRestartBtn.addEventListener('click', () => {
            if (this.onRestart) this.onRestart();
        });
    }

    showStartScreen() {
        this.overlay.classList.remove('hidden');
        this.overlayMessage.textContent = 'Press Start to Begin';
        this.startBtn.disabled = false;
        this.pauseBtn.disabled = true;
        this.restartBtn.disabled = true;
    }

    showGameOverScreen(finalScore) {
        this.overlay.classList.remove('hidden');
        this.overlayMessage.innerHTML = `Game Over<br/>Final Score: ${finalScore}`;
        this.startBtn.disabled = true;
        this.pauseBtn.disabled = true;
        this.restartBtn.disabled = false;
    }

    hideOverlay() {
        this.overlay.classList.add('hidden');
    }

    updateScore(score) {
        this.scoreBoard.textContent = `Score: ${score}`;
    }

    setGameState(state) {
        if (state === 'playing') {
            this.pauseBtn.textContent = 'Pause';
            this.pauseBtn.disabled = false;
        } else if (state === 'paused') {
            this.pauseBtn.textContent = 'Resume';
        }
    }
}

// GameEngine: orchestrates game loop
class GameEngine {
    constructor() {
        this.gridSize = 20; // 20x20 grid
        this.dataModel = new DataModel(this.gridSize);
        this.canvas = document.getElementById('gameCanvas');
        this.renderer = new Renderer(this.canvas, this.gridSize);
        this.inputHandler = new InputHandler();
        this.uiController = new UIController();

        this.gameInterval = null;

        // Bind UI controls
        this.uiController.onStart = () => this.startGame();
        this.uiController.onPause = () => this.togglePause();
        this.uiController.onRestart = () => this.restartGame();

        // Bind input
        this.inputHandler.bind((direction) => this.changeDirection(direction));

        // Initialize UI
        this.uiController.showStartScreen();
    }

    startGame() {
        if (this.dataModel.gameState === 'start' || this.dataModel.gameState === 'gameOver') {
            this.dataModel.reset();
            this.uiController.updateScore(this.dataModel.score);
            this.uiController.setGameState('playing');
            this.uiController.hideOverlay();
            this.dataModel.gameState = 'playing';
            this.setGameSpeed();
            this.runGameLoop();
            this.uiController.pauseBtn.disabled = false;
            this.uiController.startBtn.disabled = true;
            this.uiController.restartBtn.disabled = true;
        }
    }

    togglePause() {
        if (this.dataModel.gameState === 'playing') {
            this.dataModel.gameState = 'paused';
            clearInterval(this.gameInterval);
            this.uiController.setGameState('paused');
        } else if (this.dataModel.gameState === 'paused') {
            this.dataModel.gameState = 'playing';
            this.setGameSpeed();
            this.runGameLoop();
            this.uiController.setGameState('playing');
        }
    }

    restartGame() {
        clearInterval(this.gameInterval);
        this.dataModel.reset();
        this.uiController.updateScore(this.dataModel.score);
        this.uiController.showStartScreen();
        this.uiController.pauseBtn.disabled = true;
        this.uiController.startBtn.disabled = false;
        this.uiController.restartBtn.disabled = true;
        this.uiController.setGameState('start');
        this.renderer.resize();
    }

    changeDirection(direction) {
        if (this.dataModel.gameState !== 'playing') return;
        const current = this.dataModel.direction;
        // Prevent reversing
        if ((direction.x + current.x === 0 && direction.y + current.y === 0)) {
            return;
        }
        this.dataModel.direction = direction;
    }

    setGameSpeed() {
        if (this.gameInterval) clearInterval(this.gameInterval);
        this.gameInterval = setInterval(() => this.gameUpdate(), this.dataModel.speed);
    }

    gameUpdate() {
        if (this.dataModel.gameState !== 'playing') return;
        this.dataModel.updateSnake();
        if (this.dataModel.checkCollisions()) {
            this.gameOver();
            return;
        }
        this.uiController.updateScore(this.dataModel.score);
        this.renderer.render(this.dataModel);
    }

    gameOver() {
        clearInterval(this.gameInterval);
        this.dataModel.gameState = 'gameOver';
        this.uiController.showGameOverScreen(this.dataModel.score);
        this.uiController.setGameState('gameOver');
    }
}

// Initialize game
window.onload = () => {
    const game = new GameEngine();
};