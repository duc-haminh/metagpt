// script.js
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreElement = document.getElementById('score');
    
    const gridSize = 20;
    const tileCount = canvas.width / gridSize;
    let score = 0;
    
    let snake = {
        body: [{x: 10, y: 10}],
        direction: 'right',
        nextDirection: 'right'
    };
    
    let food = {
        x: Math.floor(Math.random() * tileCount),
        y: Math.floor(Math.random() * tileCount)
    };
    
    function gameLoop() {
        // Move snake
        const head = {x: snake.body[0].x, y: snake.body[0].y};
        
        switch(snake.direction) {
            case 'up': head.y--; break;
            case 'down': head.y++; break;
            case 'left': head.x--; break;
            case 'right': head.x++; break;
        }
        
        // Check wall collision
        if (head.x < 0 || head.x >= tileCount || head.y < 0 || head.y >= tileCount) {
            return gameOver();
        }
        
        // Check self collision
        for (let segment of snake.body) {
            if (segment.x === head.x && segment.y === head.y) {
                return gameOver();
            }
        }
        
        snake.body.unshift(head);
        snake.direction = snake.nextDirection;
        
        // Check food collision
        if (head.x === food.x && head.y === food.y) {
            score++;
            scoreElement.textContent = `Score: ${score}`;
            generateFood();
        } else {
            snake.body.pop();
        }
        
        drawGame();
        setTimeout(gameLoop, 100);
    }
    
    function drawGame() {
        // Clear canvas
        ctx.fillStyle = 'black';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw snake
        ctx.fillStyle = 'lime';
        for (let segment of snake.body) {
            ctx.fillRect(segment.x * gridSize, segment.y * gridSize, gridSize-2, gridSize-2);
        }
        
        // Draw food
        ctx.fillStyle = 'red';
        ctx.fillRect(food.x * gridSize, food.y * gridSize, gridSize-2, gridSize-2);
    }
    
    function generateFood() {
        food = {
            x: Math.floor(Math.random() * tileCount),
            y: Math.floor(Math.random() * tileCount)
        };
        
        // Make sure food doesn't spawn on snake
        for (let segment of snake.body) {
            if (segment.x === food.x && segment.y === food.y) {
                return generateFood();
            }
        }
    }
    
    function gameOver() {
        alert(`Game Over! Your score: ${score}`);
        document.location.reload();
    }
    
    document.addEventListener('keydown', (e) => {
        switch(e.key) {
            case 'ArrowUp':
                if (snake.direction !== 'down') snake.nextDirection = 'up';
                break;
            case 'ArrowDown':
                if (snake.direction !== 'up') snake.nextDirection = 'down';
                break;
            case 'ArrowLeft':
                if (snake.direction !== 'right') snake.nextDirection = 'left';
                break;
            case 'ArrowRight':
                if (snake.direction !== 'left') snake.nextDirection = 'right';
                break;
        }
    });
    
    gameLoop();
});