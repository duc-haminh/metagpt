// script.js
class GameEngine {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.resizeCanvas();
        
        this.gameState = 'START';
        this.playerScore = 0;
        this.aiScore = 0;
        
        this.paddles = {
            player: new Paddle(20, this.canvas.height/2 - 50, 10, 100, 8),
            ai: new Paddle(this.canvas.width - 30, this.canvas.height/2 - 50, 10, 100, 8)
        };
        
        this.ball = new Ball(this.canvas.width/2, this.canvas.height/2, 8);
        this.collisionSystem = new CollisionSystem(this.canvas);
        this.uiManager = new UIManager();
        this.stateManager = new StateManager(this);
        this.aiOpponent = new AIOpponent(this.paddles.ai);
        this.inputHandler = new InputHandler(this.paddles.player);
        
        this.init();
    }

    init() {
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
        this.gameLoop();
    }

    resizeCanvas() {
        this.canvas.width = 800;
        this.canvas.height = 400;
    }

    gameLoop(timestamp) {
        if (this.gameState === 'PLAYING') {
            this.update();
        }
        this.render();
        requestAnimationFrame((ts) => this.gameLoop(ts));
    }

    update() {
        this.inputHandler.handleInput();
        this.ball.updatePosition();
        this.aiOpponent.calculateMove(this.ball);
        
        this.collisionSystem.checkWallCollision(this.ball);
        const collision = this.collisionSystem.checkPaddleCollision(
            this.ball, 
            [this.paddles.player, this.paddles.ai]
        );
        
        if (collision) {
            // Sound effect placeholder
        }
        
        this.handleScoring();
    }

    handleScoring() {
        if (this.ball.x < 0) {
            this.aiScore++;
            this.resetPlay();
        } else if (this.ball.x > this.canvas.width) {
            this.playerScore++;
            this.resetPlay();
        }
        
        if (this.playerScore >= 11 || this.aiScore >= 11) {
            this.stateManager.transitionTo('GAME_OVER');
        }
        
        this.uiManager.updateScore(this.playerScore, this.aiScore);
    }

    resetPlay() {
        this.ball.reset();
        this.paddles.player.resetPosition();
        this.paddles.ai.resetPosition();
    }

    render() {
        this.ctx.fillStyle = '#000';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Draw paddles
        this.ctx.fillStyle = '#fff';
        this.paddles.player.draw(this.ctx);
        this.paddles.ai.draw(this.ctx);
        
        // Draw ball
        this.ctx.beginPath();
        this.ctx.arc(this.ball.x, this.ball.y, this.ball.radius, 0, Math.PI*2);
        this.ctx.fillStyle = '#fff';
        this.ctx.fill();
        this.ctx.closePath();
        
        // Draw center line
        this.ctx.setLineDash([5, 15]);
        this.ctx.beginPath();
        this.ctx.moveTo(this.canvas.width/2, 0);
        this.ctx.lineTo(this.canvas.width/2, this.canvas.height);
        this.ctx.strokeStyle = '#fff';
        this.ctx.stroke();
    }
}

class Paddle {
    constructor(x, y, width, height, speed) {
        this.x = x;
        this.y = y;
        this.width = width;
        this.height = height;
        this.speed = speed;
        this.defaultY = y;
    }

    move(direction) {
        const newY = this.y + (direction * this.speed);
        if (newY >= 0 && newY + this.height <= gameEngine.canvas.height) {
            this.y = newY;
        }
    }

    resetPosition() {
        this.y = this.defaultY;
    }

    draw(ctx) {
        ctx.fillRect(this.x, this.y, this.width, this.height);
    }
}

class Ball {
    constructor(x, y, radius) {
        this.reset(x, y);
        this.radius = radius;
        this.defaultX = x;
        this.defaultY = y;
    }

    reset() {
        this.x = this.defaultX;
        this.y = this.defaultY;
        const angle = (Math.random() * Math.PI/2) - Math.PI/4;
        this.velocity = {
            x: Math.cos(angle) * (Math.random() > 0.5 ? 5 : -5),
            y: Math.sin(angle) * 5
        };
    }

    updatePosition() {
        this.x += this.velocity.x;
        this.y += this.velocity.y;
    }
}

class InputHandler {
    constructor(playerPaddle) {
        this.playerPaddle = playerPaddle;
        this.keyStates = {};
        this.touchStartY = 0;
        
        this.initEventListeners();
    }

    initEventListeners() {
        // Keyboard
        document.addEventListener('keydown', (e) => this.keyStates[e.key] = true);
        document.addEventListener('keyup', (e) => this.keyStates[e.key] = false);
        
        // Touch
        document.addEventListener('touchstart', (e) => {
            this.touchStartY = e.touches[0].clientY;
        });
        
        document.addEventListener('touchmove', (e) => {
            const deltaY = e.touches[0].clientY - this.touchStartY;
            this.playerPaddle.move(deltaY * 0.3);
            this.touchStartY = e.touches[0].clientY;
            e.preventDefault();
        }, { passive: false });
    }

    handleInput() {
        // Player controls
        if (this.keyStates['w'] || this.keyStates['ArrowUp']) {
            this.playerPaddle.move(-1);
        }
        if (this.keyStates['s'] || this.keyStates['ArrowDown']) {
            this.playerPaddle.move(1);
        }
    }
}

class CollisionSystem {
    constructor(canvas) {
        this.canvas = canvas;
    }

    checkWallCollision(ball) {
        if (ball.y + ball.velocity.y < ball.radius || 
            ball.y + ball.velocity.y > this.canvas.height - ball.radius) {
            ball.velocity.y = -ball.velocity.y;
        }
    }

    checkPaddleCollision(ball, paddles) {
        for (const paddle of paddles) {
            if (ball.x - ball.radius < paddle.x + paddle.width &&
                ball.x + ball.radius > paddle.x &&
                ball.y > paddle.y &&
                ball.y < paddle.y + paddle.height) {
                
                const hitPos = (ball.y - (paddle.y + paddle.height/2)) / (paddle.height/2);
                const angle = hitPos * Math.PI/4;
                const direction = ball.x < this.canvas.width/2 ? 1 : -1;
                
                ball.velocity.x = direction * Math.cos(angle) * 5;
                ball.velocity.y = Math.sin(angle) * 5;
                
                return true;
            }
        }
        return false;
    }
}

class UIManager {
    constructor() {
        this.playerScoreElem = document.getElementById('player-score');
        this.aiScoreElem = document.getElementById('ai-score');
        this.gameOverModal = document.getElementById('gameOverModal');
        this.winnerText = document.getElementById('winnerText');
        
        this.initControls();
    }

    initControls() {
        document.getElementById('startBtn').addEventListener('click', () => 
            gameEngine.stateManager.transitionTo('PLAYING'));
        document.getElementById('pauseBtn').addEventListener('click', () => 
            gameEngine.stateManager.transitionTo('PAUSED'));
        document.getElementById('resetBtn').addEventListener('click', () => 
            gameEngine.stateManager.transitionTo('RESET'));
        document.getElementById('restartBtn').addEventListener('click', () => 
            gameEngine.stateManager.transitionTo('RESET'));
        
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                gameEngine.stateManager.transitionTo(
                    gameEngine.gameState === 'PAUSED' ? 'PLAYING' : 'PAUSED'
                );
            }
        });
    }

    updateScore(playerScore, aiScore) {
        this.playerScoreElem.textContent = playerScore.toString().padStart(2, '0');
        this.aiScoreElem.textContent = aiScore.toString().padStart(2, '0');
    }

    showGameOver(winner) {
        this.winnerText.textContent = `${winner} Wins!`;
        this.gameOverModal.style.display = 'flex';
    }

    toggleControls() {
        const isMobile = window.innerWidth <= 768;
        document.querySelector('.controls').style.display = 
            gameEngine.gameState === 'PLAYING' && isMobile ? 'none' : 'flex';
    }
}

class StateManager {
    constructor(gameEngine) {
        this.gameEngine = gameEngine;
    }

    transitionTo(state) {
        switch(state) {
            case 'START':
                this.gameEngine.gameState = 'START';
                this.gameEngine.resetPlay();
                this.gameEngine.uiManager.gameOverModal.style.display = 'none';
                break;
                
            case 'PLAYING':
                this.gameEngine.gameState = 'PLAYING';
                document.getElementById('pauseBtn').textContent = 'Pause';
                break;
                
            case 'PAUSED':
                this.gameEngine.gameState = 'PAUSED';
                document.getElementById('pauseBtn').textContent = 'Resume';
                break;
                
            case 'GAME_OVER':
                this.gameEngine.gameState = 'GAME_OVER';
                this.gameEngine.uiManager.showGameOver(
                    this.gameEngine.playerScore >= 11 ? 'Player' : 'AI'
                );
                break;
                
            case 'RESET':
                this.gameEngine.playerScore = 0;
                this.gameEngine.aiScore = 0;
                this.gameEngine.uiManager.updateScore(0, 0);
                this.transitionTo('START');
                break;
        }
        
        this.gameEngine.uiManager.toggleControls();
    }
}

class AIOpponent {
    constructor(paddle) {
        this.paddle = paddle;
        this.difficulty = 0.8; // Future difficulty levels (P2)
    }

    calculateMove(ball) {
        const paddleCenter = this.paddle.y + this.paddle.height/2;
        const ballFutureY = ball.y + (ball.velocity.y * 20);
        
        if (Math.abs(paddleCenter - ballFutureY) > 35) {
            const direction = ballFutureY > paddleCenter ? 1 : -1;
            this.paddle.move(direction * this.difficulty);
        }
    }
}

// Initialize game
const gameEngine = new GameEngine();