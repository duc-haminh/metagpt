// script.js
class Game {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.context = this.canvas.getContext('2d');
        this.player = new Paddle(30, this.canvas.height / 2 - 50, true);
        this.computer = new Paddle(this.canvas.width - 40, this.canvas.height / 2 - 50, false);
        this.ball = new Ball(this.canvas.width / 2, this.canvas.height / 2);
        this.score = new Score();
        this.gameState = new GameState();
        this.isRunning = false;
        this.bindEvents();
    }

    bindEvents() {
        document.getElementById('startButton').addEventListener('click', () => this.start());
        document.getElementById('pauseButton').addEventListener('click', () => this.pause());
        document.getElementById('resetButton').addEventListener('click', () => this.reset());
        document.addEventListener('keydown', (e) => this.player.move(e.key));
        document.addEventListener('keyup', (e) => this.player.stop(e.key));
    }

    start() {
        if (this.gameState.getState() === 'Start' || this.gameState.getState() === 'Pause') {
            this.gameState.setState('Game');
            this.isRunning = true;
            this.update();
        }
    }

    pause() {
        if (this.gameState.getState() === 'Game') {
            this.gameState.setState('Pause');
            this.isRunning = false;
        }
    }

    reset() {
        this.score.reset();
        this.player.reset();
        this.computer.reset();
        this.ball.reset();
        this.gameState.setState('Start');
        this.isRunning = false;
        this.render();
    }

    update() {
        if (!this.isRunning) return;

        this.ball.update();
        this.computer.move(this.ball.y);
        this.checkCollisions();
        this.render();
        requestAnimationFrame(() => this.update());
    }

    checkCollisions() {
        if (this.ball.x < 0) {
            this.score.incrementComputerScore();
            this.ball.reset();
        } else if (this.ball.x > this.canvas.width) {
            this.score.incrementPlayerScore();
            this.ball.reset();
        }

        if (this.player.collide(this.ball) || this.computer.collide(this.ball)) {
            this.ball.bounce();
        }
    }

    render() {
        this.context.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.player.draw(this.context);
        this.computer.draw(this.context);
        this.ball.draw(this.context);
        this.score.display();
    }
}

class Paddle {
    constructor(x, y, isPlayer) {
        this.x = x;
        this.y = y;
        this.width = 10;
        this.height = 100;
        this.speed = 5;
        this.isPlayer = isPlayer;
        this.upPressed = false;
        this.downPressed = false;
    }

    move(key) {
        if (this.isPlayer) {
            if (key === 'w') this.upPressed = true;
            if (key === 's') this.downPressed = true;
        }
    }

    stop(key) {
        if (this.isPlayer) {
            if (key === 'w') this.upPressed = false;
            if (key === 's') this.downPressed = false;
        }
    }

    update() {
        if (this.upPressed && this.y > 0) this.y -= this.speed;
        if (this.downPressed && this.y < 400 - this.height) this.y += this.speed;
    }

    collide(ball) {
        return ball.x < this.x + this.width && ball.x + ball.size > this.x && ball.y < this.y + this.height && ball.y + ball.size > this.y;
    }

    draw(context) {
        context.fillStyle = this.isPlayer ? 'white' : 'red';
        context.fillRect(this.x, this.y, this.width, this.height);
        this.update();
    }

    reset() {
        this.y = 200;
    }
}

class Ball {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.size = 10;
        this.speedX = 5;
        this.speedY = 3;
    }

    update() {
        this.x += this.speedX;
        this.y += this.speedY;

        if (this.y < 0 || this.y > 400 - this.size) {
            this.speedY = -this.speedY;
        }
    }

    bounce() {
        this.speedX = -this.speedX;
    }

    draw(context) {
        context.fillStyle = 'white';
        context.beginPath();
        context.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        context.fill();
    }

    reset() {
        this.x = 400;
        this.y = 200;
        this.speedX = 5;
        this.speedY = 3;
    }
}

class Score {
    constructor() {
        this.playerScore = 0;
        this.computerScore = 0;
    }

    incrementPlayerScore() {
        this.playerScore++;
    }

    incrementComputerScore() {
        this.computerScore++;
    }

    reset() {
        this.playerScore = 0;
        this.computerScore = 0;
    }

    display() {
        document.getElementById('playerScore').innerText = this.playerScore;
        document.getElementById('computerScore').innerText = this.computerScore;
    }
}

class GameState {
    constructor() {
        this.state = 'Start';
    }

    setState(state) {
        this.state = state;
    }

    getState() {
        return this.state;
    }
}

const game = new Game();