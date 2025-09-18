// app.js
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

class SceneManager {
    constructor() {
        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(75, window.innerWidth/window.innerHeight, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true });
        this.aircraftController = new AircraftController();
        this.debugControls = null;
        this.debugMode = false;

        this.initScene();
    }

    initScene() {
        // Renderer setup
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        document.body.appendChild(this.renderer.domElement);

        // Lighting
        const ambientLight = new THREE.AmbientLight(0x404040);
        const directionalLight = new THREE.DirectionalLight(0xffffff, 1);
        directionalLight.position.set(0, 100, 0);
        this.scene.add(ambientLight, directionalLight);

        // Fog
        this.scene.fog = new THREE.Fog(0x87ceeb, 50, 500);

        // Camera position
        this.camera.position.set(0, 10, 30);
        
        // Debug controls
        this.debugControls = new OrbitControls(this.camera, this.renderer.domElement);
        this.debugControls.enabled = false;

        // Add aircraft
        this.scene.add(this.aircraftController.aircraft);
        
        // Event listeners
        window.addEventListener('resize', this.handleResize.bind(this));
        window.addEventListener('keydown', (e) => this.handleDebugToggle(e));
    }

    handleResize() {
        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }

    handleDebugToggle(e) {
        if (e.key === 'd') {
            this.debugMode = !this.debugMode;
            this.debugControls.enabled = this.debugMode;
            this.aircraftController.controlsEnabled = !this.debugMode;
        }
    }
}

class AircraftController {
    constructor() {
        this.aircraft = new THREE.Group();
        this.velocity = new THREE.Vector3(0, 0, 0.1);
        this.rotationSpeed = 0.02;
        this.thrust = 0.001;
        this.controlsEnabled = true;
        
        // Create test aircraft geometry
        const geometry = new THREE.BoxGeometry(2, 1, 3);
        const material = new THREE.MeshPhongMaterial({ color: 0x555555 });
        const mesh = new THREE.Mesh(geometry, material);
        this.aircraft.add(mesh);

        // Event listeners
        document.addEventListener('keydown', (e) => this.handleKeyDown(e, true));
        document.addEventListener('keyup', (e) => this.handleKeyDown(e, false));
    }

    handleKeyDown(e, isPressed) {
        if (!this.controlsEnabled) return;

        const keyState = {};
        switch(e.key) {
            case 'ArrowUp':
                this.velocity.z += isPressed ? this.thrust : -this.thrust;
                break;
            case 'ArrowLeft':
                this.aircraft.rotation.y += isPressed ? this.rotationSpeed : -this.rotationSpeed;
                break;
            case 'ArrowRight':
                this.aircraft.rotation.y -= isPressed ? this.rotationSpeed : -this.rotationSpeed;
                break;
        }
    }

    updatePosition() {
        const direction = new THREE.Vector3(0, 0, 1);
        direction.applyQuaternion(this.aircraft.quaternion);
        this.aircraft.position.add(this.velocity.clone().multiply(direction));
    }
}

// Main application flow
const sceneManager = new SceneManager();
const clock = new THREE.Clock();

function animate() {
    requestAnimationFrame(animate);
    const delta = clock.getDelta();
    
    sceneManager.aircraftController.updatePosition();
    if (sceneManager.debugControls.enabled) sceneManager.debugControls.update();
    
    // Update HUD
    document.getElementById('altitude').textContent = `ALT: ${Math.round(sceneManager.aircraftController.aircraft.position.y)}m`;
    document.getElementById('velocity').textContent = `SPD: ${Math.round(sceneManager.aircraftController.velocity.z * 1000)}m/s`;

    sceneManager.renderer.render(sceneManager.scene, sceneManager.camera);
}

animate();