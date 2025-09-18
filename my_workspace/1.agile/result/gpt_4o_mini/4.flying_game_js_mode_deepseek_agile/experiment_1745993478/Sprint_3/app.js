// app.js
let scene, camera, renderer, aircraft;
let score = 0;
let keys = {};

function init() {
    // Set up the scene
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    renderer = new THREE.WebGLRenderer();
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.body.appendChild(renderer.domElement);

    // Add lighting
    const light = new THREE.AmbientLight(0xffffff); // soft white light
    scene.add(light);

    // Create the aircraft
    const geometry = new THREE.BoxGeometry(1, 0.5, 2);
    const material = new THREE.MeshBasicMaterial({ color: 0xff0000 });
    aircraft = new THREE.Mesh(geometry, material);
    scene.add(aircraft);

    camera.position.z = 5;

    // Event listeners for keyboard controls
    window.addEventListener('keydown', (event) => {
        keys[event.key] = true;
    });

    window.addEventListener('keyup', (event) => {
        keys[event.key] = false;
    });

    animate();
}

function animate() {
    requestAnimationFrame(animate);
    
    // Basic aircraft controls
    if (keys['ArrowUp']) {
        aircraft.position.z -= 0.1; // Move forward
    }
    if (keys['ArrowDown']) {
        aircraft.position.z += 0.1; // Move backward
    }
    if (keys['ArrowLeft']) {
        aircraft.rotation.y += 0.05; // Turn left
    }
    if (keys['ArrowRight']) {
        aircraft.rotation.y -= 0.05; // Turn right
    }

    // Update score based on position (example logic)
    score = Math.floor(aircraft.position.z * 10);
    document.getElementById('score').innerText = `Score: ${score}`;

    renderer.render(scene, camera);
}

init();