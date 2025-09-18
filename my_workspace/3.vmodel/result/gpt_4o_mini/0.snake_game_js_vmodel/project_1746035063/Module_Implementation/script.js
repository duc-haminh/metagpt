const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreDisplay = document.getElementById('score');
const mainMenu = document.getElementById('main-menu');
const gameplayScreen = document.getElementById('gameplay-screen');
const settingsScreen = document.getElementById('settings-screen');
const leaderboardScreen = document.getElementById('leaderboard-screen');
const restartButton = document.getElementById('restart-game');
const startButton = document.getElementById('start-game');
const saveSettingsButton = document.getElementById('save-settings');
const backToMenuButton = document.getElementById('back-to-menu');
const backToMenuLeaderboardButton = document.getElementById('back-to-menu-leaderboard');
const leaderboardList = document.getElementById('leaderboard-list');

let snake, food, score, isGameOver, direction;
const gridSize = 20;

function initGame() {
    snake = [{ x: 9 * gridSize, y: 9 * gridSize }];
    food = spawnFood();
    score = 0;
    isGameOver = false;
    direction = { x: 0, y: 0 };
    scoreDisplay.innerText = `Score: ${score}`;
    mainMenu.classList.add('hidden');
    gameplayScreen.classList.remove('hidden');
    gameLoop();
}

function spawnFood() {
    return {
        x: Math.floor(Math.random() * (canvas.width / gridSize)) * gridSize,
        y: Math.floor(Math.random() * (canvas.height / gridSize)) * gridSize
    };
}

function gameLoop() {
    if (isGameOver) return;
    setTimeout(() => {
        update();
        draw();
        gameLoop();
    }, 100);
}

function update() {
    const head = { x: snake[0].x + direction.x * gridSize, y: snake[0].y + direction.y * gridSize };

    if (head.x === food.x && head.y === food.y) {
        score++;
        scoreDisplay.innerText = `Score: ${score}`;
        food = spawnFood();
    } else {
        snake.pop();
    }

    if (head.x < 0 || head.x >= canvas.width || head.y < 0 || head.y >= canvas.height || collision(head)) {
        isGameOver = true;
        alert('Game Over! Your score: ' + score);
        return;
    }

    snake.unshift(head);
}

function collision(head) {
    return snake.some(segment => segment.x === head.x && segment.y === head.y);
}

function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'green';
    snake.forEach(segment => ctx.fillRect(segment.x, segment.y, gridSize, gridSize));
    ctx.fillStyle = 'red';
    ctx.fillRect(food.x, food.y, gridSize, gridSize);
}

document.addEventListener('keydown', (event) => {
    switch (event.key) {
        case 'ArrowUp':
            if (direction.y === 0) direction = { x: 0, y: -1 };
            break;
        case 'ArrowDown':
            if (direction.y === 0) direction = { x: 0, y: 1 };
            break;
        case 'ArrowLeft':
            if (direction.x === 0) direction = { x: -1, y: 0 };
            break;
        case 'ArrowRight':
            if (direction.x === 0) direction = { x: 1, y: 0 };
            break;
    }
});

startButton.addEventListener('click', initGame);
restartButton.addEventListener('click', initGame);
backToMenuButton.addEventListener('click', () => {
    settingsScreen.classList.add('hidden');
    mainMenu.classList.remove('hidden');
});
backToMenuLeaderboardButton.addEventListener('click', () => {
    leaderboardScreen.classList.add('hidden');
    mainMenu.classList.remove('hidden');
});