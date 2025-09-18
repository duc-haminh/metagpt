// script.js

// Enum definitions
const GameStateEnum = {
    START: 'START',
    PLAYING: 'PLAYING',
    PAUSED: 'PAUSED',
    GAME_OVER: 'GAME_OVER'
};

const DirectionEnum = {
    UP: 'UP',
    DOWN: 'DOWN',
    LEFT: 'LEFT',
    RIGHT: 'RIGHT'
};

// Coordinate class
class Coordinate {
    constructor(x, y) {
        this.x = x;
        this.y = y;
    }
}

// Snake class
class Snake {
    constructor(gridSize) {
        this.body = [
            new Coordinate(Math.floor(gridSize/2), Math.floor(gridSize/2))
        ];
        this.direction = DirectionEnum.RIGHT;
        this.growFlag = false;
    }

    initialize() {
        this.body = [
            new Coordinate(10, 10)
        ];
        this.direction = DirectionEnum.RIGHT;
        this.growFlag = false;
    }

    move(direction) {
        const head = this.body[0];
        let newHead;
        switch (direction) {
            case DirectionEnum.UP:
                newHead = new Coordinate(head.x, head.y - 1);
                break;
            case DirectionEnum.DOWN:
                newHead = new Coordinate(head.x, head.y + 1);
                break;
            case DirectionEnum.LEFT:
                newHead = new Coordinate(head.x - 1, head.y);
                break;
            case DirectionEnum.RIGHT:
                newHead = new Coordinate(head.x + 1, head.y);
                break;
        }
        this.body.unshift(newHead);
        if (this.growFlag) {
            this.growFlag = false;
        } else {
            this.body.pop();
        }
        this.direction = direction;
    }

    grow() {
        this.growFlag = true;
    }

    checkSelfCollision() {
        const head = this.body[0];
        for (let i = 1; i < this.body.length; i++) {
            if (this.body[i].x === head.x && this.body[i].y === head.y) {
                return true;
            }
        }
        return false;
    }

    getPositions() {
        return this.body;
    }
}

// Food class
class Food {
    constructor(gridSize) {
        this.position = new Coordinate(0, 0);
        this.gridSize = gridSize;
    }

    generatePosition(occupiedPositions) {
        let valid = false;
        while (!valid) {
            const x = Math.floor(Math.random() * this.gridSize);
            const y = Math.floor(Math.random() * this.gridSize);
            // Check if position is occupied
            valid = true;
            for (let pos of occupiedPositions) {
                if (pos.x === x && pos.y === y) {
                    valid = false;
                    break;
                }
            }
            if (valid) {
                this.position = new Coordinate(x, y);
            }
        }
    }

    getPosition() {
        return this.position;
    }
}

// UI class
class UI {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.context = this.canvas.getContext('2d');
        this.scoreDisplay = document.getElementById('score');
        this.statusDisplay = document.getElementById('status');
        this.gridSize = 20; // 20x20 grid
        this.cellSize = this.canvas.width / this.gridSize;
    }

    renderGrid() {
        // Optional: draw grid lines
        this.context.strokeStyle = '#e0e0e0';
        for (let i = 0; i <= this.gridSize; i++) {
            // Vertical lines
            this.context.beginPath();
            this.context.moveTo(i * this.cellSize, 0);
            this.context.lineTo(i * this.cellSize, this.canvas.height);
            this.context.stroke();
            // Horizontal lines
            this.context.beginPath();
            this.context.moveTo(0, i * this.cellSize);
            this.context.lineTo(this.canvas.width, i * this.cellSize);
            this.context.stroke();
        }
    }

    updateScore(score) {
        this.scoreDisplay.innerText = `Score: ${score}`;
    }

    showStartScreen() {
        this.statusDisplay.innerText = "Press 'Start Game' to begin.";
    }

    showGameOverScreen(finalScore) {
        this.statusDisplay.innerText = `Game Over! Final Score: ${finalScore}`;
    }

    showPauseScreen() {
        this.statusDisplay.innerText = "Paused.";
    }

    updateSnakePosition(snake) {
        // Clear previous drawing
        this.context.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.renderGrid();

        // Draw snake
        this.context.fillStyle = 'green';
        for (let segment of snake.getPositions()) {
            this.context.fillRect(
                segment.x * this.cellSize,
                segment.y * this.cellSize,
                this.cellSize,
                this.cellSize
            );
        }
    }

    updateFoodPosition(food) {
        const pos = food.getPosition();
        this.context.fillStyle = 'red';
        this.context.fillRect(
            pos.x * this.cellSize,
            pos.y * this.cellSize,
            this.cellSize,
            this.cellSize
        );
    }

    update() {
        // For now, do nothing here; individual updates are handled separately
    }
}

// InputHandler class
class InputHandler {
    constructor() {
        this.currentDirection = DirectionEnum.RIGHT;
        this.keyDownListener = this.onKeyDown.bind(this);
    }

    initialize() {
        document.addEventListener('keydown', this.keyDownListener);
    }

    onKeyDown(event) {
        const key = event.key;
        switch (key) {
            case 'ArrowUp':
            case 'w':
            case 'W':
                if (this.currentDirection !== DirectionEnum.DOWN) {
                    this.currentDirection = DirectionEnum.UP;
                }
                break;
            case 'ArrowDown':
            case 's':
            case 'S':
                if (this.currentDirection !== DirectionEnum.UP) {
                    this.currentDirection = DirectionEnum.DOWN;
                }
                break;
            case 'ArrowLeft':
            case 'a':
            case 'A':
                if (this.currentDirection !== DirectionEnum.RIGHT) {
                    this.currentDirection = DirectionEnum.LEFT;
                }
                break;
            case 'ArrowRight':
            case 'd':
            case 'D':
                if (this.currentDirection !== DirectionEnum.LEFT) {
                    this.currentDirection = DirectionEnum.RIGHT;
                }
                break;
        }
    }

    getDirection() {
        return this.currentDirection;
    }
}

// StateController class
class StateController {
    constructor() {
        this.currentState = GameStateEnum.START;
    }

    changeState(newState) {
        this.currentState = newState;
        // Additional actions can be added here if needed
    }

    handleUserInput() {
        // Placeholder if needed
    }

    pause() {
        this.changeState(GameStateEnum.PAUSED);
    }

    resume() {
        this.changeState(GameStateEnum.PLAYING);
    }

    reset() {
        this.changeState(GameStateEnum.START);
    }
}

// GameEngine class
class GameEngine {
    constructor() {
        this.gridSize = 20;
        this.speed = 200; // milliseconds per move
        this.minSpeed = 50; // minimum speed
        this.speedIncrement = 10; // speed increase per threshold
        this.scoreThresholds = [5, 10, 15, 20]; // thresholds for difficulty
        this.score = 0;
        this.snake = new Snake(this.gridSize);
        this.food = new Food(this.gridSize);
        this.ui = new UI();
        this.inputHandler = new InputHandler();
        this.stateController = new StateController();
        this.gameInterval = null;
        this.obstacles = []; // optional, for future extension
    }

    initialize() {
        this.ui.renderGrid();
        this.inputHandler.initialize();
        this.ui.showStartScreen();
        this.score = 0;
        this.snake.initialize();
        this.generateFood();
        this.updateScore();
        this.stateController.changeState(GameStateEnum.START);
        this.attachButtons();
    }

    attachButtons() {
        document.getElementById('startBtn').onclick = () => {
            if (this.stateController.currentState !== GameStateEnum.PLAYING) {
                this.startGame();
            }
        };
        document.getElementById('pauseBtn').onclick = () => {
            if (this.stateController.currentState === GameStateEnum.PLAYING) {
                this.pauseGame();
            }
        };
        document.getElementById('resumeBtn').onclick = () => {
            if (this.stateController.currentState === GameStateEnum.PAUSED) {
                this.resumeGame();
            }
        };
        document.getElementById('restartBtn').onclick = () => {
            this.stopGame();
            this.startGame();
        };
    }

    startGame() {
        if (this.gameInterval) clearInterval(this.gameInterval);
        this.stateController.changeState(GameStateEnum.PLAYING);
        this.ui.statusDisplay.innerText = "";
        this.gameInterval = setInterval(() => {
            this.update();
        }, this.speed);
    }

    pauseGame() {
        if (this.gameInterval) {
            clearInterval(this.gameInterval);
            this.stateController.pause();
            this.ui.showPauseScreen();
        }
    }

    resumeGame() {
        if (this.stateController.currentState === GameStateEnum.PAUSED) {
            this.stateController.changeState(GameStateEnum.PLAYING);
            this.ui.statusDisplay.innerText = "";
            this.gameInterval = setInterval(() => {
                this.update();
            }, this.speed);
        }
    }

    stopGame() {
        if (this.gameInterval) clearInterval(this.gameInterval);
        this.stateController.changeState(GameStateEnum.GAME_OVER);
        this.ui.showGameOverScreen(this.score);
    }

    update() {
        if (this.stateController.currentState !== GameStateEnum.PLAYING) return;

        const direction = this.inputHandler.getDirection();
        this.snake.move(direction);
        if (this.checkCollisions()) {
            this.stopGame();
            return;
        }
        this.checkFoodConsumption();
        this.ui.updateSnakePosition(this.snake);
        this.ui.updateFoodPosition(this.food);
        this.updateScore();
        this.increaseDifficulty();
    }

    moveSnake() {
        // Not used separately; movement handled in update()
    }

    checkCollisions() {
        const head = this.snake.getPositions()[0];
        // Wall collision
        if (head.x < 0 || head.x >= this.gridSize || head.y < 0 || head.y >= this.gridSize) {
            return true;
        }
        // Self collision
        if (this.snake.checkSelfCollision()) {
            return true;
        }
        // Future: obstacle collision
        return false;
    }

    generateFood() {
        const occupied = this.snake.getPositions();
        this.food.generatePosition(occupied);
    }

    checkFoodConsumption() {
        const head = this.snake.getPositions()[0];
        const foodPos = this.food.getPosition();
        if (head.x === foodPos.x && head.y === foodPos.y) {
            this.snake.grow();
            this.score += 1;
            this.generateFood();
        }
    }

    increaseDifficulty() {
        // Increase speed at certain thresholds
        for (let threshold of this.scoreThresholds) {
            if (this.score === threshold) {
                this.speed = Math.max(this.minSpeed, this.speed - this.speedIncrement);
                if (this.stateController.currentState === GameStateEnum.PLAYING) {
                    clearInterval(this.gameInterval);
                    this.gameInterval = setInterval(() => {
                        this.update();
                    }, this.speed);
                }
                break;
            }
        }
    }

    getGameState() {
        return {
            state: this.stateController.currentState,
            score: this.score,
            speed: this.speed
        };
    }

    updateScore() {
        this.ui.updateScore(this.score);
    }
}

// Instantiate and initialize the game
const game = new GameEngine();
game.initialize();