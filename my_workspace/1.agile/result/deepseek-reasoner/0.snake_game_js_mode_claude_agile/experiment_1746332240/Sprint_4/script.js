// script.js
const CELL_SIZE = 30;
const GRID_SIZE = 20;

class GameGrid {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.initializeGrid();
    }

    initializeGrid() {
        // Draw grid lines
        this.ctx.strokeStyle = '#ddd';
        for(let i = 0; i <= GRID_SIZE; i++) {
            this.ctx.beginPath();
            this.ctx.moveTo(i * CELL_SIZE, 0);
            this.ctx.lineTo(i * CELL_SIZE, this.canvas.height);
            this.ctx.stroke();
            
            this.ctx.beginPath();
            this.ctx.moveTo(0, i * CELL_SIZE);
            this.ctx.lineTo(this.canvas.width, i * CELL_SIZE);
            this.ctx.stroke();
        }
    }

    drawCell(x, y, color, isFood = false) {
        this.ctx.fillStyle = color;
        if(isFood) {
            this.ctx.beginPath();
            this.ctx.arc(
                x * CELL_SIZE + CELL_SIZE/2,
                y * CELL_SIZE + CELL_SIZE/2,
                CELL_SIZE/2 - 2,
                0,
                Math.PI * 2
            );
            this.ctx.fill();
        } else {
            this.ctx.fillRect(
                x * CELL_SIZE + 1,
                y * CELL_SIZE + 1,
                CELL_SIZE - 2,
                CELL_SIZE - 2
            );
        }
    }

    spawnFood(snakeSegments) {
        let newFood;
        do {
            newFood = {
                x: Math.floor(Math.random() * GRID_SIZE),
                y: Math.floor(Math.random() * GRID_SIZE)
            };
        } while(snakeSegments.some(seg => seg.x === newFood.x && seg.y === newFood.y));
        
        return newFood;
    }
}

class Snake {
    constructor() {
        this.segments = [{x: 10, y: 10}];
        this.currentDir = 'right';
        this.nextDir = 'right';
    }

    move() {
        this.currentDir = this.nextDir;
        const head = {...this.segments[0]};
        
        switch(this.currentDir) {
            case 'up': head.y--; break;
            case 'down': head.y++; break;
            case 'left': head.x--; break;
            case 'right': head.x++; break;
        }

        this.segments.unshift(head);
        this.segments.pop();
    }

    changeDirection(newDir) {
        const oppositeDirs = {
            up: 'down', down: 'up',
            left: 'right', right: 'left'
        };
        
        if (newDir !== oppositeDirs[this.currentDir]) {
            this.nextDir = newDir;
        }
    }

    checkSelfCollision() {
        const head = this.segments[0];
        return this.segments
            .slice(1)
            .some(seg => seg.x === head.x && seg.y === head.y);
    }

    grow() {
        const tail = {...this.segments[this.segments.length-1]};
        this.segments.push(tail);
    }
}

class GameController {
    constructor() {
        this.grid = new GameGrid();
        this.snake = new Snake();
        this.food = this.grid.spawnFood(this.snake.segments);
        this.score = 0;
        this.isRunning = true;
        
        document.addEventListener('keydown', (e) => this.handleInput(e));
        this.gameLoop();
    }

    handleInput(e) {
        const directions = {
            ArrowUp: 'up',
            ArrowDown: 'down',
            ArrowLeft: 'left',
            ArrowRight: 'right'
        };
        
        if (directions[e.key]) {
            this.snake.changeDirection(directions[e.key]);
        }
    }

    detectCollisions() {
        const head = this.snake.segments[0];
        
        // Wall collision
        if(head.x < 0 || head.x >= GRID_SIZE ||
           head.y < 0 || head.y >= GRID_SIZE) {
            return true;
        }
        
        return this.snake.checkSelfCollision();
    }

    updateScore() {
        document.getElementById('score').textContent = `Score: ${this.score}`;
    }

    gameLoop() {
        if(!this.isRunning) return;

        // Clear previous frame
        this.grid.ctx.clearRect(0, 0, this.grid.canvas.width, this.grid.canvas.height);
        this.grid.initializeGrid();

        // Move snake
        this.snake.move();

        // Check collisions
        if(this.detectCollisions()) {
            this.isRunning = false;
            alert('Game Over!');
            return;
        }

        // Check food consumption
        const head = this.snake.segments[0];
        if(head.x === this.food.x && head.y === this.food.y) {
            this.snake.grow();
            this.score++;
            this.updateScore();
            this.food = this.grid.spawnFood(this.snake.segments);
        }

        // Draw elements
        this.snake.segments.forEach(seg => 
            this.grid.drawCell(seg.x, seg.y, '#4CAF50'));
        this.grid.drawCell(this.food.x, this.food.y, 'red', true);

        requestAnimationFrame(() => this.gameLoop());
    }
}

// Start game
new GameController();