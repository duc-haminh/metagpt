// script.js
class Position {
  constructor(x, y) {
    this.x = x;
    this.y = y;
  }
}

class Snake {
  constructor(gridSize) {
    this.bodySegments = [new Position(Math.floor(gridSize/2), Math.floor(gridSize/2))];
    this.direction = { x: 0, y: -1 }; // initial direction: up
    this.growFlag = false;
  }

  move() {
    const head = this.bodySegments[0];
    const newX = head.x + this.direction.x;
    const newY = head.y + this.direction.y;
    const newHead = new Position(newX, newY);
    this.bodySegments.unshift(newHead);
    if (!this.growFlag) {
      this.bodySegments.pop();
    } else {
      this.growFlag = false;
    }
  }

  grow() {
    this.growFlag = true;
  }

  checkCollision(gridSize) {
    const head = this.bodySegments[0];
    // Check wall collision
    if (head.x < 0 || head.x >= gridSize || head.y < 0 || head.y >= gridSize) {
      return true;
    }
    // Check self collision
    for (let i = 1; i < this.bodySegments.length; i++) {
      const segment = this.bodySegments[i];
      if (segment.x === head.x && segment.y === head.y) {
        return true;
      }
    }
    return false;
  }
}

class Food {
  constructor(gridSize) {
    this.gridSize = gridSize;
    this.position = this.placeFood([]);
  }

  placeFood(snakeBody) {
    let newPos;
    do {
      newPos = new Position(
        Math.floor(Math.random() * this.gridSize),
        Math.floor(Math.random() * this.gridSize)
      );
    } while (snakeBody.some(segment => segment.x === newPos.x && segment.y === newPos.y));
    this.position = newPos;
    return newPos;
  }
}

class Renderer {
  constructor(canvasId, gridSize) {
    this.canvas = document.getElementById(canvasId);
    this.context = this.canvas.getContext('2d');
    this.gridSize = gridSize;
    this.cellSize = this.canvas.width / gridSize;
  }

  clear() {
    this.context.fillStyle = '#000';
    this.context.fillRect(0, 0, this.canvas.width, this.canvas.height);
  }

  drawGrid() {
    this.context.strokeStyle = '#333';
    for (let i = 0; i <= this.gridSize; i++) {
      this.context.beginPath();
      this.context.moveTo(i * this.cellSize, 0);
      this.context.lineTo(i * this.cellSize, this.canvas.height);
      this.context.stroke();

      this.context.beginPath();
      this.context.moveTo(0, i * this.cellSize);
      this.context.lineTo(this.canvas.width, i * this.cellSize);
      this.context.stroke();
    }
  }

  drawSnake(snake) {
    this.context.fillStyle = '#0f0';
    for (const segment of snake.bodySegments) {
      this.context.fillRect(
        segment.x * this.cellSize,
        segment.y * this.cellSize,
        this.cellSize,
        this.cellSize
      );
    }
  }

  drawFood(food) {
    this.context.fillStyle = '#f00';
    this.context.fillRect(
      food.position.x * this.cellSize,
      food.position.y * this.cellSize,
      this.cellSize,
      this.cellSize
    );
  }
}

class ScoreBoard {
  constructor() {
    this.currentScore = 0;
    this.highScore = parseInt(localStorage.getItem('highScore')) || 0;
    this.updateDisplay();
  }

  updateScore() {
    this.currentScore++;
    if (this.currentScore > this.highScore) {
      this.highScore = this.currentScore;
      localStorage.setItem('highScore', this.highScore);
    }
    this.updateDisplay();
  }

  reset() {
    this.currentScore = 0;
    this.updateDisplay();
  }

  updateDisplay() {
    document.getElementById('currentScore').textContent = this.currentScore;
    document.getElementById('highScore').textContent = this.highScore;
  }
}

class GameController {
  constructor() {
    this.gridSize = 20;
    this.renderer = new Renderer('gameCanvas', this.gridSize);
    this.scoreBoard = new ScoreBoard();
    this.snake = new Snake(this.gridSize);
    this.food = new Food(this.gridSize);
    this.gameInterval = null;
    this.isRunning = false;

    this.setupControls();
    this.handleKeyDown = this.handleKeyDown.bind(this);
  }

  setupControls() {
    document.getElementById('startBtn').addEventListener('click', () => this.startGame());
    document.getElementById('pauseBtn').addEventListener('click', () => this.pauseGame());
    document.getElementById('restartBtn').addEventListener('click', () => this.restartGame());
  }

  startGame() {
    if (this.isRunning) return;
    this.isRunning = true;
    document.addEventListener('keydown', this.handleKeyDown);
    this.gameInterval = setInterval(() => this.update(), 150);
  }

  pauseGame() {
    if (!this.isRunning) return;
    clearInterval(this.gameInterval);
    this.isRunning = false;
    document.removeEventListener('keydown', this.handleKeyDown);
  }

  restartGame() {
    this.pauseGame();
    this.snake = new Snake(this.gridSize);
    this.food = new Food(this.gridSize);
    this.scoreBoard.reset();
    this.renderer.clear();
    this.render();
  }

  handleKeyDown(e) {
    const key = e.key;
    const dir = this.snake.direction;
    if (key === 'ArrowUp' && dir.y !== 1) {
      this.snake.direction = { x: 0, y: -1 };
    } else if (key === 'ArrowDown' && dir.y !== -1) {
      this.snake.direction = { x: 0, y: 1 };
    } else if (key === 'ArrowLeft' && dir.x !== 1) {
      this.snake.direction = { x: -1, y: 0 };
    } else if (key === 'ArrowRight' && dir.x !== -1) {
      this.snake.direction = { x: 1, y: 0 };
    }
  }

  update() {
    this.snake.move();

    if (this.snake.checkCollision(this.gridSize)) {
      this.pauseGame();
      alert('Game Over! Your score: ' + this.scoreBoard.currentScore);
      return;
    }

    // Check if snake eats food
    const head = this.snake.bodySegments[0];
    if (head.x === this.food.position.x && head.y === this.food.position.y) {
      this.snake.grow();
      this.scoreBoard.updateScore();
      this.food.placeFood(this.snake.bodySegments);
    }

    this.render();
  }

  render() {
    this.renderer.clear();
    this.renderer.drawGrid();
    this.renderer.drawSnake(this.snake);
    this.renderer.drawFood(this.food);
  }
}

const game = new GameController();