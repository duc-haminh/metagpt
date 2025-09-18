// app.js

// Basic setup variables
let scene, camera, renderer;
let aircraft, aircraftControls;
let obstacles = [];
let clock, deltaTime;
let gameState = 'initial'; // 'initial', 'playing', 'paused', 'gameover'
let score = 0;
let flightTime = 0;
let scoreElement = document.getElementById('score');
let timeElement = document.getElementById('time');

const keys = {
    ArrowUp: false,
    ArrowDown: false,
    ArrowLeft: false,
    ArrowRight: false
};

// Initialize scene
init();
animate();

function init() {
    // Scene
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x87ceeb); // Sky blue

    // Camera
    camera = new THREE.PerspectiveCamera(
        75,
        window.innerWidth / window.innerHeight,
        0.1,
        1000
    );
    camera.position.set(0, 5, 10);
    camera.lookAt(0, 0, 0);

    // Renderer
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.body.appendChild(renderer.domElement);

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight.position.set(10, 20, 10);
    scene.add(directionalLight);

    // Aircraft
    const aircraftGeometry = new THREE.ConeGeometry(0.5, 1.5, 8);
    const aircraftMaterial = new THREE.MeshStandardMaterial({ color: 0xff0000 });
    aircraft = new THREE.Mesh(aircraftGeometry, aircraftMaterial);
    aircraft.rotation.x = Math.PI / 2; // Point forward
    aircraft.position.set(0, 2, 0);
    scene.add(aircraft);

    // Controls object
    aircraftControls = {
        velocity: new THREE.Vector3(),
        rotationSpeed: THREE.MathUtils.degToRad(60), // degrees per second
        moveSpeed: 10 // units per second
    };

    // Obstacles (static for now)
    createObstacles();

    // Clock
    clock = new THREE.Clock();

    // Event listeners
    window.addEventListener('resize', onWindowResize, false);
    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('keyup', onKeyUp);

    // UI buttons
    document.getElementById('startBtn').addEventListener('click', () => {
        if (gameState === 'initial' || gameState === 'gameover') {
            startGame();
        }
    });
    document.getElementById('pauseBtn').addEventListener('click', () => {
        if (gameState === 'playing') {
            pauseGame();
        }
    });
    document.getElementById('restartBtn').addEventListener('click', () => {
        restartGame();
    });
}

function createObstacles() {
    const obstacleGeometry = new THREE.BoxGeometry(1, 2, 1);
    const obstacleMaterial = new THREE.MeshStandardMaterial({ color: 0x000000 });
    for (let i = 0; i < 20; i++) {
        const obstacle = new THREE.Mesh(obstacleGeometry, obstacleMaterial);
        obstacle.position.x = (Math.random() - 0.5) * 20;
        obstacle.position.y = 1;
        obstacle.position.z = -i * 20 - 50; // spread along z
        scene.add(obstacle);
        obstacles.push(obstacle);
    }
}

function onWindowResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}

function onKeyDown(event) {
    if (event.code in keys) {
        keys[event.code] = true;
    }
}

function onKeyUp(event) {
    if (event.code in keys) {
        keys[event.code] = false;
    }
}

function startGame() {
    gameState = 'playing';
    clock.start();
    score = 0;
    flightTime = 0;
    updateUI();
}

function pauseGame() {
    gameState = 'paused';
    clock.stop();
}

function restartGame() {
    // Reset aircraft position
    aircraft.position.set(0, 2, 0);
    aircraft.rotation.set(0, 0, 0);
    // Reset obstacles
    obstacles.forEach((obs, index) => {
        obs.position.x = (Math.random() - 0.5) * 20;
        obs.position.y = 1;
        obs.position.z = -index * 20 - 50;
    });
    score = 0;
    flightTime = 0;
    updateUI();
    gameState = 'initial';
    clock.stop();
}

function updateUI() {
    scoreElement.innerText = `Score: ${score}`;
    timeElement.innerText = `Time: ${Math.floor(flightTime)}s`;
}

function animate() {
    requestAnimationFrame(animate);

    if (gameState === 'playing') {
        deltaTime = clock.getDelta();
        flightTime += deltaTime;

        handleControls(deltaTime);
        updateObstacles(deltaTime);
        checkCollisions();

        updateUI();
    }

    // Make camera follow aircraft
    camera.position.lerp(
        new THREE.Vector3(aircraft.position.x, aircraft.position.y + 2, aircraft.position.z + 10),
        0.1
    );
    camera.lookAt(aircraft.position);

    renderer.render(scene, camera);
}

function handleControls(delta) {
    // Basic forward movement
    const moveDistance = aircraftControls.moveSpeed * delta;
    const rotationAngle = aircraftControls.rotationSpeed * delta;

    // Rotation
    if (keys.ArrowLeft) {
        aircraft.rotation.y += rotationAngle;
    }
    if (keys.ArrowRight) {
        aircraft.rotation.y -= rotationAngle;
    }
    if (keys.ArrowUp) {
        aircraft.position.y += moveDistance;
    }
    if (keys.ArrowDown) {
        aircraft.position.y -= moveDistance;
    }

    // Forward movement
    const forward = new THREE.Vector3(0, 0, -1);
    forward.applyEuler(aircraft.rotation);
    aircraft.position.add(forward.multiplyScalar(moveDistance));
}

function updateObstacles(delta) {
    // Move obstacles towards the aircraft to simulate forward motion
    obstacles.forEach(obs => {
        obs.position.z += 20 * delta; // move towards positive z
        if (obs.position.z > camera.position.z + 10) {
            // Reset obstacle to far ahead
            obs.position.x = (Math.random() - 0.5) * 20;
            obs.position.z = -Math.random() * 200 - 50;
        }
    });
}

function checkCollisions() {
    const aircraftBox = new THREE.Box3().setFromObject(aircraft);
    for (let obs of obstacles) {
        const obstacleBox = new THREE.Box3().setFromObject(obs);
        if (aircraftBox.intersectsBox(obstacleBox)) {
            // Collision detected
            gameOver();
            break;
        }
    }
}

function gameOver() {
    gameState = 'gameover';
    alert('Game Over! Your score: ' + score);
    clock.stop();
}