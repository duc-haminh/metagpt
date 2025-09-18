// script.js
document.addEventListener('DOMContentLoaded', () => {
    // Game constants
    const CANVAS_WIDTH = 800;
    const CANVAS_HEIGHT = 500;
    const PADDLE_WIDTH = 15;
    const PADDLE_HEIGHT = 100;
    const BALL_RADIUS = 10;
    const PADDLE_SPEED = 8;
    const INITIAL_BALL_SPEED = 5;
    const WINNING_SCORE = 5;
    const HITS_FOR_SPEED_INCREASE = 3;
    const SPEED_INCREASE_FACTOR = 1.2;

    // Game elements
    const canvas = document.getElementById('game-canvas');
    const ctx = canvas.getContext('2d');
    const player1Score = document.getElementById('player1-score');
    const player2Score = document.getElementById('player2-score');
    const startBtn = document.getElementById('start-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const resetBtn = document.getElementById('reset-btn');
    const gameOverDiv = document.getElementById('game-over');
    const winnerText = document.getElementById('winner-text');
    const restartBtn = document.getElementById('restart-btn');

    // Sound effects
    const paddleHitSound = document.getElementById('paddle-hit');
    const wallHitSound = document.getElementById('wall-hit');
    const scoreSound = document.getElementById('score');

    // Game state
    const gameState = {
        isRunning: false,
        isPaused: false,
        scores: [0, 0],
        ballPosition: { x: CANVAS_WIDTH / 2, y: CANVAS_HEIGHT / 2 },
        ballVelocity: { x: INITIAL_BALL_SPEED, y: INITIAL_BALL_SPEED },
        paddlePositions: [
            { x: 30, y: CANVAS_HEIGHT / 2 - PADDLE_HEIGHT / 2 }, // Player 1
            { x: CANVAS_WIDTH - 30 - PADDLE_WIDTH, y: CANVAS_HEIGHT / 2 - PADDLE_HEIGHT / 2 } // Player 2
        ],
        consecutiveHits: 0,
        ballSpeed: INITIAL_BALL_SPEED
    };

    // Input state
    const inputState = {
        player1: { up: false, down: false },
        player2: { up: false, down: false }
    };

    // Game Engine
    const GameEngine = {
        startGame: () => {
            gameState.isRunning = true;
            gameState.isPaused = false;
            gameOverDiv.style.display = 'none';
            requestAnimationFrame(GameEngine.gameLoop);
        },

        pauseGame: () => {
            gameState.isPaused = !gameState.isPaused;
            if (!gameState.isPaused && gameState.isRunning) {
                requestAnimationFrame(GameEngine.gameLoop);
            }
        },

        resetGame: () => {
            gameState.isRunning = false;
            gameState.isPaused = false;
            gameState.scores = [0, 0];
            gameState.ballPosition = { x: CANVAS_WIDTH / 2, y: CANVAS_HEIGHT / 2 };
            gameState.ballVelocity = { 
                x: INITIAL_BALL_SPEED * (Math.random() > 0.5 ? 1 : -1), 
                y: INITIAL_BALL_SPEED * (Math.random() > 0.5 ? 1 : -1) 
            };
            gameState.paddlePositions = [
                { x: 30, y: CANVAS_HEIGHT / 2 - PADDLE_HEIGHT / 2 },
                { x: CANVAS_WIDTH - 30 - PADDLE_WIDTH, y: CANVAS_HEIGHT / 2 - PADDLE_HEIGHT / 2 }
            ];
            gameState.consecutiveHits = 0;
            gameState.ballSpeed = INITIAL_BALL_SPEED;
            
            player1Score.textContent = '0';
            player2Score.textContent = '0';
            gameOverDiv.style.display = 'none';
            
            UIManager.renderGame();
        },

        updateGameState: () => {
            PaddleController.updatePaddlePositions();
            BallPhysics.updateBallPosition();
            CollisionDetection.checkCollision();
            ScoreManager.checkWinCondition();
        },

        gameLoop: () => {
            if (!gameState.isRunning || gameState.isPaused) return;

            ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
            
            GameEngine.updateGameState();
            UIManager.renderGame();
            
            requestAnimationFrame(GameEngine.gameLoop);
        }
    };

    // Paddle Controller
    const PaddleController = {
        handleInput: (event, isKeyDown) => {
            switch (event.key) {
                case 'w':
                    inputState.player1.up = isKeyDown;
                    break;
                case 's':
                    inputState.player1.down = isKeyDown;
                    break;
                case 'ArrowUp':
                    inputState.player2.up = isKeyDown;
                    break;
                case 'ArrowDown':
                    inputState.player2.down = isKeyDown;
                    break;
            }
        },

        updatePaddlePositions: () => {
            // Player 1 paddle
            if (inputState.player1.up && gameState.paddlePositions[0].y > 0) {
                gameState.paddlePositions[0].y -= PADDLE_SPEED;
            }
            if (inputState.player1.down && gameState.paddlePositions[0].y < CANVAS_HEIGHT - PADDLE_HEIGHT) {
                gameState.paddlePositions[0].y += PADDLE_SPEED;
            }

            // Player 2 paddle
            if (inputState.player2.up && gameState.paddlePositions[1].y > 0) {
                gameState.paddlePositions[1].y -= PADDLE_SPEED;
            }
            if (inputState.player2.down && gameState.paddlePositions[1].y < CANVAS_HEIGHT - PADDLE_HEIGHT) {
                gameState.paddlePositions[1].y += PADDLE_SPEED;
            }
        }
    };

    // Ball Physics
    const BallPhysics = {
        updateBallPosition: () => {
            gameState.ballPosition.x += gameState.ballVelocity.x;
            gameState.ballPosition.y += gameState.ballVelocity.y;
        },

        adjustBallVelocity: (paddleIndex) => {
            // Reverse horizontal direction
            gameState.ballVelocity.x = -gameState.ballVelocity.x;
            
            // Adjust vertical velocity based on where the ball hits the paddle
            const paddle = gameState.paddlePositions[paddleIndex];
            const hitPosition = (gameState.ballPosition.y - (paddle.y + PADDLE_HEIGHT / 2)) / (PADDLE_HEIGHT / 2);
            gameState.ballVelocity.y = hitPosition * gameState.ballSpeed;
            
            // Increase speed after certain number of hits
            gameState.consecutiveHits++;
            if (gameState.consecutiveHits >= HITS_FOR_SPEED_INCREASE) {
                gameState.ballSpeed *= SPEED_INCREASE_FACTOR;
                gameState.consecutiveHits = 0;
                
                // Normalize velocity
                const speed = Math.sqrt(gameState.ballVelocity.x * gameState.ballVelocity.x + 
                                       gameState.ballVelocity.y * gameState.ballVelocity.y);
                gameState.ballVelocity.x = (gameState.ballVelocity.x / speed) * gameState.ballSpeed;
                gameState.ballVelocity.y = (gameState.ballVelocity.y / speed) * gameState.ballSpeed;
            }
            
            SoundManager.playSound('paddle');
        }
    };

    // Collision Detection
    const CollisionDetection = {
        checkCollision: () => {
            // Wall collisions (top and bottom)
            if (gameState.ballPosition.y - BALL_RADIUS <= 0 || 
                gameState.ballPosition.y + BALL_RADIUS >= CANVAS_HEIGHT) {
                gameState.ballVelocity.y = -gameState.ballVelocity.y;
                SoundManager.playSound('wall');
            }

            // Paddle collisions
            for (let i = 0; i < gameState.paddlePositions.length; i++) {
                const paddle = gameState.paddlePositions[i];
                if (
                    gameState.ballPosition.x - BALL_RADIUS < paddle.x + PADDLE_WIDTH &&
                    gameState.ballPosition.x + BALL_RADIUS > paddle.x &&
                    gameState.ballPosition.y - BALL_RADIUS < paddle.y + PADDLE_HEIGHT &&
                    gameState.ballPosition.y + BALL_RADIUS > paddle.y
                ) {
                    BallPhysics.adjustBallVelocity(i);
                    break;
                }
            }

            // Scoring (left and right boundaries)
            if (gameState.ballPosition.x - BALL_RADIUS <= 0) {
                ScoreManager.updateScore(1);
                SoundManager.playSound('score');
            } else if (gameState.ballPosition.x + BALL_RADIUS >= CANVAS_WIDTH) {
                ScoreManager.updateScore(0);
                SoundManager.playSound('score');
            }
        }
    };

    // Score Manager
    const ScoreManager = {
        updateScore: (playerIndex) => {
            gameState.scores[playerIndex]++;
            if (playerIndex === 0) {
                player1Score.textContent = gameState.scores[playerIndex];
            } else {
                player2Score.textContent = gameState.scores[playerIndex];
            }
            
            // Reset ball
            gameState.ballPosition = { x: CANVAS_WIDTH / 2, y: CANVAS_HEIGHT / 2 };
            gameState.ballVelocity = { 
                x: INITIAL_BALL_SPEED * (playerIndex === 0 ? 1 : -1), 
                y: INITIAL_BALL_SPEED * (Math.random() > 0.5 ? 1 : -1) 
            };
            gameState.consecutiveHits = 0;
            gameState.ballSpeed = INITIAL_BALL_SPEED;
        },

        checkWinCondition: () => {
            if (gameState.scores[0] >= WINNING_SCORE || gameState.scores[1] >= WINNING_SCORE) {
                gameState.isRunning = false;
                const winner = gameState.scores[0] >= WINNING_SCORE ? 'Player 1' : 'Player 2';
                winnerText.textContent = `${winner} wins!`;
                gameOverDiv.style.display = 'block';
            }
        }
    };

    // Sound Manager
    const SoundManager = {
        playSound: (soundType) => {
            // In a real implementation, we would play the actual sound
            // For this example, we'll just log the sound event
            console.log(`Playing ${soundType} sound`);
        }
    };

    // UI Manager
    const UIManager = {
        renderGame: () => {
            // Draw paddles
            ctx.fillStyle = '#4CAF50';
            gameState.paddlePositions.forEach(paddle => {
                ctx.fillRect(paddle.x, paddle.y, PADDLE_WIDTH, PADDLE_HEIGHT);
            });

            // Draw ball
            ctx.beginPath();
            ctx.arc(gameState.ballPosition.x, gameState.ballPosition.y, BALL_RADIUS, 0, Math.PI * 2);
            ctx.fillStyle = '#ffffff';
            ctx.fill();
            ctx.closePath();

            // Draw center line
            ctx.beginPath();
            ctx.setLineDash([10, 10]);
            ctx.moveTo(CANVAS_WIDTH / 2, 0);
            ctx.lineTo(CANVAS_WIDTH / 2, CANVAS_HEIGHT);
            ctx.strokeStyle = '#4CAF50';
            ctx.stroke();
            ctx.setLineDash([]);
        },

        updateUI: () => {
            // UI updates are handled directly in other components
        }
    };

    // Event listeners
    startBtn.addEventListener('click', GameEngine.startGame);
    pauseBtn.addEventListener('click', GameEngine.pauseGame);
    resetBtn.addEventListener('click', GameEngine.resetGame);
    restartBtn.addEventListener('click', GameEngine.resetGame);

    document.addEventListener('keydown', (e) => PaddleController.handleInput(e, true));
    document.addEventListener('keyup', (e) => PaddleController.handleInput(e, false));

    // Initialize canvas
    canvas.width = CANVAS_WIDTH;
    canvas.height = CANVAS_HEIGHT;

    // Initial render
    UIManager.renderGame();
});