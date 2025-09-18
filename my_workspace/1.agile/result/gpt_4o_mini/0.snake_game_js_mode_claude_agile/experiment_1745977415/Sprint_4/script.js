// script.js
const canvas = document.getElementById('gameArea');
const ctx = canvas.getContext('2d');
const gridSize = 20;
const canvasSize = 400; // 20 cells * 20 pixels each
canvas.width = canvasSize;
canvas.height = canvasSize;

let snake = [{ x: 9, y: 9 }];
let direction = { x: 0, y: 0 };
let food = { x: 0, y: 0 };
let score = 0;

function initializeGame() {
    generateFood();
    document.addEventListener('keydown', changeDirection);
    setInterval(updateGame, 100);
}

function updateGame() {
    moveSnake();
    if (checkCollision()) {
        alert('Game Over! Your score: ' + score);
        resetGame();
    }
    if (snake[0].x === food.x && snake[0].y === food.y) {
        score++;
        generateFood();
        growSnake();
    }
    drawGame();
}

function moveSnake() {
    const head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };
    snake.unshift(head);
    snake.pop();
}

function changeDirection(event) {
    switch (event.key) {
        case 'ArrowUp':
            direction = { x: 0, y: -1 };
            break;
        case 'ArrowDown':
            direction = { x: 0, y: 1 };
            break;
        case 'ArrowLeft':
            direction = { x: -1, y: 0 };
            break;
        case 'ArrowRight':
            direction = { x: 1, y: 0 };
            break;
    }
}

function generateFood() {
    food.x = Math.floor(Math.random() * (canvasSize / gridSize));
    food.y = Math.floor(Math.random() * (canvasSize / gridSize));
}

function growSnake() {
    snake.push({}); // Add a new segment to the snake
}

function checkCollision() {
    const head = snake[0];
    return head.x < 0 || head.x >= canvasSize / gridSize || head.y < 0 || head.y >= canvasSize / gridSize || 
           snake.slice(1).some(segment => segment.x === head.x && segment.y === head.y);
}

function drawGame() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'green';
    snake.forEach(segment => {
        ctx.fillRect(segment.x * gridSize, segment.y * gridSize, gridSize, gridSize);
    });
    ctx.fillStyle = 'red';
    ctx.fillRect(food.x * gridSize, food.y * gridSize, gridSize, gridSize);
    document.getElementById('score').innerText = 'Score: ' + score;
}

function resetGame() {
    snake = [{ x: 9, y: 9 }];
    direction = { x: 0, y: 0 };
    score = 0;
    generateFood();
}

initializeGame();