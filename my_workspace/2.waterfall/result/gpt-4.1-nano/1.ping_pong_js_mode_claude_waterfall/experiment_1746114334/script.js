// script.js

// Game Classes and Logic Implementation

// Constants
const CANVAS_ID = 'gameCanvas';
const UI_OVERLAY_ID = 'uiOverlay';
const START_BTN_ID = 'startBtn';
const PAUSE_BTN_ID = 'pauseBtn';
const RESTART_BTN_ID = 'restartBtn';
const GAME_OVER_OVERLAY_ID = 'gameOverOverlay';
const FINAL_SCORE_ID = 'finalScore';
const RESTART_OVERLAY_BTN_ID = 'restartOverlayBtn';

const GAME_STATES = {
    START: 'start',
    PLAYING: 'playing',
    PAUSED: 'paused',
    GAMEOVER: 'gameover'
};

class Paddle {
    constructor(x, y, width, height, upKey, downKey, isAI = false) {
        this.x = x;
        this.y = y;
        this.width = width;
        this.height = height;
        this.speed = 6;
        this.upKey = upKey;
        this.downKey = downKey;
        this.isAI = isAI;
        this.moveUp = false;
        this.moveDown = false;
    }

    move() {
        if (this.moveUp) {
            this.y -= this.speed;
        } else if (this.moveDown) {
            this.y += this.speed;
        }
        // Keep within bounds
        if (this.y < 0) this.y = 0;
        if (this.y + this.height > game.canvas.height) this.y = game.canvas.height - this.height;
    }

    render(ctx) {
        ctx.fillStyle = '#fff';
        ctx.fillRect(this.x, this.y, this.width, this.height);
    }
}

class Ball {
    constructor(x, y, radius) {
        this.x = x;
        this.y = y;
        this.radius = radius;
        this.velocityX = 4 * (Math.random() > 0.5 ? 1 : -1);
        this.velocityY = 2 * (Math.random() > 0.5 ? 1 : -1);
    }

    updatePhysics() {
        this.x += this.velocityX;
        this.y += this.velocityY;
    }

    detectCollision(paddles) {
        // Collide with top and bottom walls
        if (this.y - this.radius <= 0 || this.y + this.radius >= game.canvas.height) {
            this.velocityY = -this.velocityY;
        }

        // Collide with paddles
        for (let paddle of paddles) {
            if (
                this.x - this.radius < paddle.x + paddle.width &&
                this.x + this.radius > paddle.x &&
                this.y + this.radius > paddle.y &&
                this.y - this.radius < paddle.y + paddle.height
            ) {
                // Reflect ball
                this.velocityX = -this.velocityX;
                // Slightly alter velocityY based on where it hits the paddle
                const hitPos = (this.y - (paddle.y + paddle.height / 2)) / (paddle.height / 2);
                this.velocityY += hitPos * 2; // tweak as needed
            }
        }
    }

    render(ctx) {
        ctx.fillStyle = '#fff';
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
        ctx.fill();
    }
}

class ScoreBoard {
    constructor() {
        this.scorePlayer1 = 0;
        this.scorePlayer2 = 0;
        this.maxScore = 10; // optional, can be adjusted
    }

    updateScore(winner) {
        if (winner === 1) {
            this.scorePlayer1++;
        } else if (winner === 2) {
            this.scorePlayer2++;
        }
    }

    display(ctx, width) {
        ctx.fillStyle = '#fff';
        ctx.font = '48px Arial';
        ctx.textAlign = 'left';
        ctx.fillText(this.scorePlayer1, 20, 50);
        ctx.textAlign = 'right';
        ctx.fillText(this.scorePlayer2, width - 20, 50);
    }

    isGameOver() {
        return this.scorePlayer1 >= this.maxScore || this.scorePlayer2 >= this.maxScore;
    }

    getWinner() {
        if (this.scorePlayer1 >= this.maxScore) return 1;
        if (this.scorePlayer2 >= this.maxScore) return 2;
        return null;
    }
}

class InputHandler {
    constructor(game) {
        this.game = game;
        this.keys = {};

        window.addEventListener('keydown', (e) => {
            this.keys[e.key] = true;
            this.handleKeyDown(e);
        });
        window.addEventListener('keyup', (e) => {
            this.keys[e.key] = false;
            this.handleKeyUp(e);
        });
        // Touch controls can be added here if needed
    }

    handleKeyDown(e) {
        // Player 1 controls: W/S or Arrow Up/Down
        if (e.key === 'ArrowUp') {
            this.game.paddle2.moveUp = true;
        } else if (e.key === 'ArrowDown') {
            this.game.paddle2.moveDown = true;
        }
        // Player 2 controls: W/S
        if (e.key === 'w' || e.key === 'W') {
            this.game.paddle1.moveUp = true;
        } else if (e.key === 's' || e.key === 'S') {
            this.game.paddle1.moveDown = true;
        }
        // For AI, no controls needed
    }

    handleKeyUp(e) {
        if (e.key === 'ArrowUp') {
            this.game.paddle2.moveUp = false;
        } else if (e.key === 'ArrowDown') {
            this.game.paddle2.moveDown = false;
        }
        if (e.key === 'w' || e.key === 'W') {
            this.game.paddle1.moveUp = false;
        } else if (e.key === 's' || e.key === 'S') {
            this.game.paddle1.moveDown = false;
        }
    }
}

class PhysicsEngine {
    constructor() {
        // Placeholder if needed
    }
    // For now, physics are handled within Ball class
}

class UIManager {
    constructor() {
        this.startBtn = document.getElementById(START_BTN_ID);
        this.pauseBtn = document.getElementById(PAUSE_BTN_ID);
        this.restartBtn = document.getElementById(RESTART_BTN_ID);
        this.gameOverOverlay = document.getElementById(GAME_OVER_OVERLAY_ID);
        this.finalScoreText = document.getElementById(FINAL_SCORE_ID);
        this.restartOverlayBtn = document.getElementById(RESTART_OVERLAY_BTN_ID);
        this.pauseOverlay = document.getElementById('pauseOverlay');

        this.startBtn.addEventListener('click', () => {
            this.game.setState(GAME_STATES.PLAYING);
        });
        this.pauseBtn.addEventListener('click', () => {
            if (this.game.state === GAME_STATES.PLAYING) {
                this.game.setState(GAME_STATES.PAUSED);
            } else if (this.game.state === GAME_STATES.PAUSED) {
                this.game.setState(GAME_STATES.PLAYING);
            }
        });
        this.restartBtn.addEventListener('click', () => {
            this.game.reset();
            this.setOverlayHidden(this.gameOverOverlay);
            this.setOverlayHidden(this.pauseOverlay);
            this.game.setState(GAME_STATES.START);
        });
        this.restartOverlayBtn.addEventListener('click', () => {
            this.game.reset();
            this.setOverlayHidden(this.gameOverOverlay);
            this.setOverlayHidden(this.pauseOverlay);
            this.game.setState(GAME_STATES.START);
        });
    }

    setGameReference(game) {
        this.game = game;
    }

    showGameOver(winnerScore) {
        this.finalScoreText.textContent = `Final Score - Player 1: ${this.game.scoreBoard.scorePlayer1} | Player 2: ${this.game.scoreBoard.scorePlayer2}`;
        this.setOverlayHidden(this.gameOverOverlay, false);
    }

    showPause() {
        this.setOverlayHidden(this.pauseOverlay, false);
    }

    hidePause() {
        this.setOverlayHidden(this.pauseOverlay, true);
    }

    setOverlayHidden(element, hide = true) {
        if (hide) {
            element.classList.add('hidden');
        } else {
            element.classList.remove('hidden');
        }
    }
}

class Game {
    constructor() {
        this.canvas = document.getElementById(CANVAS_ID);
        this.ctx = this.canvas.getContext('2d');
        this.state = GAME_STATES.START;
        this.scoreBoard = new ScoreBoard();
        this.uiManager = new UIManager();
        this.uiManager.setGameReference(this);
        this.inputHandler = new InputHandler(this);
        this.ball = null;
        this.paddle1 = null; // Left paddle
        this.paddle2 = null; // Right paddle
        this.animationFrameId = null;
        this.lastTime = 0;
        this.aiEnabled = true; // Set to false for two-player
        this.init();
    }

    init() {
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
        this.reset();
        this.setState(GAME_STATES.START);
    }

    resizeCanvas() {
        const container = document.getElementById('gameContainer');
        const rect = container.getBoundingClientRect();
        this.canvas.width = rect.width;
        this.canvas.height = rect.height;
    }

    reset() {
        this.scoreBoard = new ScoreBoard();
        const width = this.canvas.width;
        const height = this.canvas.height;
        const paddleWidth = 10;
        const paddleHeight = 100;
        this.paddle1 = new Paddle(20, height / 2 - paddleHeight / 2, paddleWidth, paddleHeight, 'w', 's', false);
        this.paddle2 = new Paddle(width - 20 - paddleWidth, height / 2 - paddleHeight / 2, paddleWidth, paddleHeight, 'ArrowUp', 'ArrowDown', this.aiEnabled);
        this.ball = new Ball(width / 2, height / 2, 10);
    }

    setState(newState) {
        this.state = newState;
        if (newState === GAME_STATES.START) {
            this.stop();
            this.showStartScreen();
        } else if (newState === GAME_STATES.PLAYING) {
            this.hideStartScreen();
            this.start();
        } else if (newState === GAME_STATES.PAUSED) {
            this.pause();
            this.uiManager.showPause();
        } else if (newState === GAME_STATES.GAMEOVER) {
            this.stop();
            this.uiManager.showGameOver();
        }
    }

    start() {
        this.lastTime = performance.now();
        this.loop();
    }

    pause() {
        cancelAnimationFrame(this.animationFrameId);
    }

    stop() {
        cancelAnimationFrame(this.animationFrameId);
    }

    loop() {
        this.animationFrameId = requestAnimationFrame((timestamp) => {
            const delta = timestamp - this.lastTime;
            this.lastTime = timestamp;
            this.update(delta);
            this.render();
            if (this.state === GAME_STATES.PLAYING) {
                this.loop();
            }
        });
    }

    update(delta) {
        if (this.state !== GAME_STATES.PLAYING) return;

        // Update paddles
        this.paddle1.move();
        this.paddle2.move();

        // AI movement for paddle2
        if (this.paddle2.isAI) {
            this.aiMovePaddle(this.paddle2);
        }

        // Update ball physics
        this.ball.updatePhysics();
        this.ball.detectCollision([this.paddle1, this.paddle2]);

        // Check for scoring
        if (this.ball.x - this.ball.radius < 0) {
            // Player 2 scores
            this.scoreBoard.updateScore(2);
            this.resetBall();
        } else if (this.ball.x + this.ball.radius > this.canvas.width) {
            // Player 1 scores
            this.scoreBoard.updateScore(1);
            this.resetBall();
        }

        // Check game over
        if (this.scoreBoard.isGameOver()) {
            this.setState(GAME_STATES.GAMEOVER);
        }
    }

    resetBall() {
        this.ball.x = this.canvas.width / 2;
        this.ball.y = this.canvas.height / 2;
        // Randomize initial direction
        this.ball.velocityX = 4 * (Math.random() > 0.5 ? 1 : -1);
        this.ball.velocityY = 2 * (Math.random() > 0.5 ? 1 : -1);
    }

    render() {
        const ctx = this.ctx;
        ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        // Draw net line
        ctx.strokeStyle = '#555';
        ctx.lineWidth = 2;
        ctx.setLineDash([5, 5]);
        ctx.beginPath();
        ctx.moveTo(this.canvas.width / 2, 0);
        ctx.lineTo(this.canvas.width / 2, this.canvas.height);
        ctx.stroke();
        ctx.setLineDash([]);

        // Render paddles and ball
        this.paddle1.render(ctx);
        this.paddle2.render(ctx);
        this.ball.render(ctx);

        // Render scores
        this.scoreBoard.display(ctx, this.canvas.width);
    }

    showStartScreen() {
        // Optional: implement start screen overlay
    }

    hideStartScreen() {
        // Optional: hide start overlay
    }

    aiMovePaddle(paddle) {
        // Simple AI: follow the ball with some delay
        const targetY = this.ball.y - paddle.height / 2;
        if (paddle.y + paddle.height / 2 < this.ball.y - 10) {
            paddle.moveDown = true;
            paddle.moveUp = false;
        } else if (paddle.y + paddle.height / 2 > this.ball.y + 10) {
            paddle.moveUp = true;
            paddle.moveDown = false;
        } else {
            paddle.moveUp = false;
            paddle.moveDown = false;
        }
        paddle.move();
    }
}

// Initialize game
const game = new Game();