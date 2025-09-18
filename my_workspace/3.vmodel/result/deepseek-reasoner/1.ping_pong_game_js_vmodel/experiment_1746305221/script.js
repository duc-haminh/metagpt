// script.js
class GameEngine {
    constructor() {
        this.config = {
            max_score: 11,
            initial_ball_speed: 8,
            score_reset_delay: 2000
        };
        
        this.physics = new PhysicsEngine();
        this.input = new InputHandler();
        this.ui = new UIController();
        this.sound = new SoundManager();
        this.stateManager = new GameStateManager();
        
        this.lastFrameTime = 0;
        this.isRunning = false;
        
        this.init();
    }

    init() {
        this.input.bindKeys('KeyW', 'KeyS', 'ArrowUp', 'ArrowDown');
        this.ui.initCanvas();
        this.sound.init();
        this.registerEventListeners();
        this.stateManager.setState('START');
        this.gameLoop();
    }

    registerEventListeners() {
        window.addEventListener('keydown', (e) => {
            if (e.code === 'Space') this.handleSpace();
            if (e.code === 'Escape') this.handleEscape();
        });
    }

    handleSpace() {
        const state = this.stateManager.currentState;
        if (state === 'START' || state === 'GAME_OVER') {
            this.startGame();
        }
    }

    handleEscape() {
        if (this.stateManager.currentState === 'PLAYING') {
            this.stateManager.setState('PAUSED');
        } else if (this.stateManager.currentState === 'PAUSED') {
            this.stateManager.setState('PLAYING');
        }
    }

    startGame() {
        this.stateManager.resetScores();
        this.physics.resetBall(true);
        this.stateManager.setState('PLAYING');
        this.isRunning = true;
    }

    gameLoop(timestamp) {
        requestAnimationFrame(this.gameLoop.bind(this));
        
        if (!this.isRunning) return;
        
        const deltaTime = timestamp - this.lastFrameTime;
        this.lastFrameTime = timestamp;

        if (deltaTime < 1000 / 60) return;

        this.processFrame(deltaTime);
        this.ui.renderFrame(
            this.stateManager.state,
            this.physics.ball,
            [this.physics.paddle1, this.physics.paddle2]
        );
    }

    processFrame(deltaTime) {
        const collisions = this.physics.calculateFrame(deltaTime);
        this.handleCollisions(collisions);
        this.checkScore();
        this.input.updatePaddles(this.physics.paddle1, this.physics.paddle2, deltaTime);
    }

    handleCollisions(collisions) {
        collisions.forEach(collision => {
            if (collision.type === 'paddle') {
                this.sound.playEffect('PADDLE', collision.x);
                this.ui.ballHitEffect();
            } else if (collision.type === 'wall') {
                this.sound.playEffect('WALL', collision.x);
            }
        });
    }

    checkScore() {
        const ball = this.physics.ball;
        if (ball.position.x < 0) {
            this.handleScore(2);
        } else if (ball.position.x > this.ui.canvas.width) {
            this.handleScore(1);
        }
    }

    handleScore(player) {
        this.stateManager.incrementScore(player);
        this.sound.playEffect('SCORE');
        this.ui.scoreFlash(player);
        
        if (this.stateManager.hasWinner()) {
            this.gameOver();
        } else {
            setTimeout(() => this.physics.resetBall(false), this.config.score_reset_delay);
        }
    }

    gameOver() {
        this.isRunning = false;
        this.stateManager.setState('GAME_OVER');
        this.sound.playEffect('VICTORY');
    }
}

class PhysicsEngine {
    constructor() {
        this.config = {
            ball_speed_increment: 0.2,
            max_ball_speed: 15,
            paddle_bounce_angle: 45
        };
        
        this.ball = {
            position: { x: 0, y: 0 },
            speed: { dx: 0, dy: 0 },
            acceleration: 1
        };
        
        this.paddle1 = { y: 0, height: 80, last_hit_time: 0 };
        this.paddle2 = { y: 0, height: 80, last_hit_time: 0 };
        
        this.resetBall(true);
    }

    resetBall(resetSpeed) {
        this.ball.position = { x: 400, y: 300 };
        if (resetSpeed) {
            const angle = Math.random() * Math.PI/2 - Math.PI/4;
            this.ball.speed = {
                dx: Math.cos(angle) * 8 * (Math.random() > 0.5 ? 1 : -1),
                dy: Math.sin(angle) * 8
            };
        }
        this.ball.acceleration = 1;
    }

    calculateFrame(deltaTime) {
        const collisions = [];
        
        // Ball movement
        this.ball.position.x += this.ball.speed.dx * deltaTime;
        this.ball.position.y += this.ball.speed.dy * deltaTime;

        // Wall collisions
        if (this.ball.position.y < 0 || this.ball.position.y > 600) {
            this.ball.speed.dy *= -1;
            collisions.push({ type: 'wall', x: this.ball.position.x });
        }

        // Paddle collisions
        const paddleCollision = (paddle, isLeft) => {
            const paddleX = isLeft ? 20 : 780 - 20;
            return (
                this.ball.position.x < paddleX + 20 &&
                this.ball.position.x > paddleX - 20 &&
                this.ball.position.y > paddle.y &&
                this.ball.position.y < paddle.y + paddle.height
            );
        };

        if (paddleCollision(this.paddle1, true) || paddleCollision(this.paddle2, false)) {
            this.ball.speed.dx *= -1;
            this.ball.acceleration = Math.min(
                this.config.max_ball_speed,
                this.ball.acceleration + this.config.ball_speed_increment
            );
            this.ball.speed.dx *= this.ball.acceleration;
            this.ball.speed.dy *= this.ball.acceleration;
            collisions.push({ type: 'paddle', x: this.ball.position.x });
        }

        return collisions;
    }
}

class InputHandler {
    constructor() {
        this.config = {
            paddle_speed: 10,
            input_smoothing: 0.2
        };
        
        this.keys = {};
        this.paddle1Target = 0;
        this.paddle2Target = 0;
        
        window.addEventListener('keydown', (e) => this.keys[e.code] = true);
        window.addEventListener('keyup', (e) => this.keys[e.code] = false);
    }

    bindKeys(p1Up, p1Down, p2Up, p2Down) {
        this.p1UpKey = p1Up;
        this.p1DownKey = p1Down;
        this.p2UpKey = p2Up;
        this.p2DownKey = p2Down;
    }

    updatePaddles(paddle1, paddle2, deltaTime) {
        // Player 1 movement
        let p1Dir = 0;
        if (this.keys[this.p1UpKey]) p1Dir -= 1;
        if (this.keys[this.p1DownKey]) p1Dir += 1;
        this.paddle1Target += p1Dir * this.config.paddle_speed * deltaTime;
        paddle1.y = this.applySmoothing(paddle1.y, this.paddle1Target, 0, 520);

        // Player 2 movement
        let p2Dir = 0;
        if (this.keys[this.p2UpKey]) p2Dir -= 1;
        if (this.keys[this.p2DownKey]) p2Dir += 1;
        this.paddle2Target += p2Dir * this.config.paddle_speed * deltaTime;
        paddle2.y = this.applySmoothing(paddle2.y, this.paddle2Target, 0, 520);
    }

    applySmoothing(current, target, min, max) {
        let smoothed = current + (target - current) * this.config.input_smoothing;
        return Math.max(min, Math.min(max, smoothed));
    }
}

class UIController {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.score1Elem = document.getElementById('player1Score');
        this.score2Elem = document.getElementById('player2Score');
        this.overlays = {
            start: document.getElementById('startOverlay'),
            gameOver: document.getElementById('gameOverOverlay'),
            pause: document.getElementById('pauseOverlay')
        };
    }

    initCanvas() {
        this.canvas.width = 800;
        this.canvas.height = 600;
    }

    renderFrame(state, ball, paddles) {
        this.ctx.fillStyle = '#000';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // Draw paddles
        this.ctx.fillStyle = '#fff';
        this.ctx.fillRect(20, paddles[0].y, 20, paddles[0].height);
        this.ctx.fillRect(760, paddles[1].y, 20, paddles[1].height);

        // Draw ball
        this.ctx.beginPath();
        this.ctx.arc(ball.position.x, ball.position.y, 10, 0, Math.PI*2);
        this.ctx.fillStyle = '#4CAF50';
        this.ctx.fill();

        // Draw net
        this.ctx.setLineDash([5, 15]);
        this.ctx.beginPath();
        this.ctx.moveTo(400, 0);
        this.ctx.lineTo(400, 600);
        this.ctx.strokeStyle = '#fff';
        this.ctx.stroke();

        // Update overlays
        Object.values(this.overlays).forEach(o => o.style.display = 'none');
        if (state.current_state === 'START') this.overlays.start.style.display = 'block';
        if (state.current_state === 'GAME_OVER') {
            this.overlays.gameOver.style.display = 'block';
            document.getElementById('winner').textContent = 
                state.scores.player1 > state.scores.player2 ? 1 : 2;
        }
        if (state.current_state === 'PAUSED') this.overlays.pause.style.display = 'block';
    }

    scoreFlash(player) {
        const elem = player === 1 ? this.score1Elem : this.score2Elem;
        elem.classList.add('flash');
        setTimeout(() => elem.classList.remove('flash'), 500);
    }

    ballHitEffect() {
        this.ctx.fillStyle = 'rgba(255, 255, 0, 0.3)';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    }
}

class SoundManager {
    constructor() {
        this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
        this.gainNode = this.audioContext.createGain();
        this.gainNode.connect(this.audioContext.destination);
    }

    init() {
        // Basic sound generation
        this.sounds = {
            PADDLE: this.createSound(200, 0.2),
            WALL: this.createSound(100, 0.1),
            SCORE: this.createSound(600, 0.3),
            VICTORY: this.createSound([392, 523, 659], 0.5)
        };
    }

    createSound(freq, duration) {
        return () => {
            const osc = this.audioContext.createOscillator();
            const gain = this.audioContext.createGain();
            
            if (Array.isArray(freq)) {
                freq.forEach((f, i) => {
                    const osc = this.audioContext.createOscillator();
                    osc.frequency.setValueAtTime(f, this.audioContext.currentTime + i * 0.1);
                    osc.connect(gain);
                    osc.start(this.audioContext.currentTime + i * 0.1);
                    osc.stop(this.audioContext.currentTime + i * 0.1 + duration);
                });
            } else {
                osc.frequency.setValueAtTime(freq, this.audioContext.currentTime);
                osc.connect(gain);
                osc.start();
                osc.stop(this.audioContext.currentTime + duration);
            }
            
            gain.connect(this.gainNode);
            gain.gain.exponentialRampToValueAtTime(0.001, this.audioContext.currentTime + duration);
        };
    }

    playEffect(type, positionX) {
        if (this.sounds[type]) {
            const pan = positionX ? (positionX / 800 * 2 - 1) : 0;
            const panner = this.audioContext.createStereoPanner();
            panner.pan.setValueAtTime(pan, this.audioContext.currentTime);
            this.gainNode.disconnect();
            this.gainNode.connect(panner);
            panner.connect(this.audioContext.destination);
            this.sounds[type]();
        }
    }
}

class GameStateManager {
    constructor() {
        this.state = {
            scores: { player1: 0, player2: 0 },
            current_state: 'START',
            session_stats: { total_hits: 0, longest_rally: 0 }
        };
    }

    setState(newState) {
        this.state.current_state = newState;
    }

    incrementScore(player) {
        this.state.scores[`player${player}`]++;
    }

    hasWinner() {
        return this.state.scores.player1 >= 11 || this.state.scores.player2 >= 11;
    }

    resetScores() {
        this.state.scores = { player1: 0, player2: 0 };
    }
}

// Initialize game
const game = new GameEngine();