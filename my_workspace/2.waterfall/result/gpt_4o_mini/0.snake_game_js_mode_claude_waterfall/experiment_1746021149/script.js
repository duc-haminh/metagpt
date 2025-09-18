// script.js
class Game {
    constructor() {
        this.snake = new Snake();
        this.food = new Food();
        this.score = new Score();
        this.ui = new UI();
        this.state = 'START';
        this.gameLoop = null;
        this.gridSize = 20;
        this.cellSize = 20;
        this.init();
    }

    init() {
        this.ui.showStartScreen();
        this.bindEvents();
    }

    bindEvents() {
        document.getElementById('start-button').addEventListener('click', () => this.start());
        document.getElementById('resume-button').addEventListener('click', () => this.resume());
        document.getElementById('restart-button').addEventListener('click', () => this.restart());
        document.getElementById('restart-button-game-over').addEventListener('click', () => this.restart());
        window.addEventListener('keydown', (e) => this.handleKeyPress(e));
    }

    start() {
        this.state = 'PLAYING';
        this.score.reset();
        this.snake.reset();
        this.food.generate(this.snake.body);
        this.ui.updateScore(this.score.getScore());
        this.ui.hideStartScreen();
        this.gameLoop = setInterval(() => this.update(), 100);
    }

    update() {
        if (this.state === 'PLAYING') {
            this.snake.move();
            if (this.snake.checkCollision(this.gridSize)) {
                this.gameOver();
            }
            if (this.snake.eat(this.food.position)) {
                this.food.generate(this.snake.body);
                this.score.increase();
                this.ui.updateScore(this.score.getScore());
                this.adjustDifficulty();
            }
            this.render();
        }
    }

    render() {
        const gameArea = document.getElementById('game-area');
        gameArea.innerHTML = '';
        this.snake.body.forEach(segment => {
            const cell = document.createElement('div');
            cell.classList.add('cell', 'snake');
            gameArea.appendChild(cell);
        });
        const foodCell = document.createElement('div');
        foodCell.classList.add('cell', 'food');
        gameArea.appendChild(foodCell);
    }

    handleKeyPress(e) {
        if (this.state === 'PLAYING') {
            switch (e.key) {
                case 'ArrowUp':
                case 'w':
                    this.snake.changeDirection(0, -1);
                    break;
                case 'ArrowDown':
                case 's':
                    this.snake.changeDirection(0, 1);
                    break;
                case 'ArrowLeft':
                case 'a':
                    this.snake.changeDirection(-1, 0);
                    break;
                case 'ArrowRight':
                case 'd':
                    this.snake.changeDirection(1, 0);
                    break;
                case 'p':
                    this.pause();
                    break;
            }
        }
    }

    pause() {
        this.state = 'PAUSED';
        clearInterval(this.gameLoop);
        this.ui.showPauseMenu();
    }

    resume() {
        this.state = 'PLAYING';
        this.gameLoop = setInterval(() => this.update(), 100);
        this.ui.hidePauseMenu();
    }

    gameOver() {
        this.state = 'GAME_OVER';
        clearInterval(this.gameLoop);
        this.ui.showGameOver(this.score.getScore());
    }

    restart() {
        this.state = 'START';
        this.ui.hideGameOver();
        this.start();
    }

    adjustDifficulty() {
        if (this.score.getScore() % 5 === 0) {
            clearInterval(this.gameLoop);
            this.gameLoop = setInterval(() => this.update(), Math.max(50, 100 - this.score.getScore() * 2));
        }
    }
}

class Snake {
    constructor() {
        this.body = [{ x: 10, y: 10 }];
        this.direction = { x: 0, y: 0 };
    }

    reset() {
        this.body = [{ x: 10, y: 10 }];
        this.direction = { x: 0, y: 0 };
    }

    move() {
        const head = { x: this.body[0].x + this.direction.x, y: this.body[0].y + this.direction.y };
        this.body.unshift(head);
        this.body.pop();
    }

    changeDirection(x, y) {
        this.direction = { x, y };
    }

    checkCollision(gridSize) {
        const head = this.body[0];
        return head.x < 0 || head.x >= gridSize || head.y < 0 || head.y >= gridSize || this.body.slice(1).some(segment => segment.x === head.x && segment.y === head.y);
    }

    eat(foodPosition) {
        if (this.body[0].x === foodPosition.x && this.body[0].y === foodPosition.y) {
            this.grow();
            return true;
        }
        return false;
    }

    grow() {
        this.body.push({});
    }
}

class Food {
    constructor() {
        this.position = { x: 0, y: 0 };
    }

    generate(snakeBody) {
        do {
            this.position.x = Math.floor(Math.random() * 20);
            this.position.y = Math.floor(Math.random() * 20);
        } while (snakeBody.some(segment => segment.x === this.position.x && segment.y === this.position.y));
    }
}

class Score {
    constructor() {
        this.currentScore = 0;
    }

    increase() {
        this.currentScore++;
    }

    getScore() {
        return this.currentScore;
    }

    reset() {
        this.currentScore = 0;
    }
}

class UI {
    showStartScreen() {
        document.getElementById('start-screen').style.display = 'flex';
        document.getElementById('pause-menu').style.display = 'none';
        document.getElementById('game-over-screen').style.display = 'none';
    }

    hideStartScreen() {
        document.getElementById('start-screen').style.display = 'none';
    }

    showPauseMenu() {
        document.getElementById('pause-menu').style.display = 'flex';
    }

    hidePauseMenu() {
        document.getElementById('pause-menu').style.display = 'none';
    }

    showGameOver(finalScore) {
        document.getElementById('final-score').innerText = `Final Score: ${finalScore}`;
        document.getElementById('game-over-screen').style.display = 'flex';
    }

    hideGameOver() {
        document.getElementById('game-over-screen').style.display = 'none';
    }

    updateScore(score) {
        document.getElementById('score-display').innerText = `Score: ${score}`;
    }
}

const game = new Game();