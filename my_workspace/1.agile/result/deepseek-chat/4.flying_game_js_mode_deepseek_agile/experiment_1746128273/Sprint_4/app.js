// app.js
class SkyVoyager {
    constructor() {
        this.initScene();
        this.createAircraft();
        this.setupControls();
        this.animate();
    }

    initScene() {
        // Scene setup
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x87CEEB); // Sky blue
        
        // Camera
        this.camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        this.camera.position.set(0, 5, 15);
        this.camera.lookAt(0, 0, 0);
        
        // Renderer
        this.renderer = new THREE.WebGLRenderer({ antialias: true });
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        document.body.appendChild(this.renderer.domElement);
        
        // Lighting
        const ambientLight = new THREE.AmbientLight(0x404040);
        this.scene.add(ambientLight);
        
        const directionalLight = new THREE.DirectionalLight(0xffffff, 1);
        directionalLight.position.set(1, 1, 1);
        this.scene.add(directionalLight);
        
        // Simple ground
        const groundGeometry = new THREE.PlaneGeometry(100, 100);
        const groundMaterial = new THREE.MeshStandardMaterial({ 
            color: 0x2E8B57,
            side: THREE.DoubleSide
        });
        this.ground = new THREE.Mesh(groundGeometry, groundMaterial);
        this.ground.rotation.x = -Math.PI / 2;
        this.scene.add(this.ground);
        
        // Handle window resize
        window.addEventListener('resize', () => {
            this.camera.aspect = window.innerWidth / window.innerHeight;
            this.camera.updateProjectionMatrix();
            this.renderer.setSize(window.innerWidth, window.innerHeight);
        });
    }

    createAircraft() {
        // Simple aircraft model (will be replaced with proper model later)
        this.aircraft = new THREE.Group();
        
        const bodyGeometry = new THREE.BoxGeometry(2, 0.5, 3);
        const bodyMaterial = new THREE.MeshStandardMaterial({ color: 0x555555 });
        const body = new THREE.Mesh(bodyGeometry, bodyMaterial);
        
        const wingGeometry = new THREE.BoxGeometry(3, 0.1, 1.5);
        const wingMaterial = new THREE.MeshStandardMaterial({ color: 0x777777 });
        const wing = new THREE.Mesh(wingGeometry, wingMaterial);
        wing.position.y = -0.2;
        
        this.aircraft.add(body);
        this.aircraft.add(wing);
        this.aircraft.position.y = 5;
        
        this.scene.add(this.aircraft);
        
        // Aircraft properties
        this.speed = 0;
        this.maxSpeed = 0.2;
        this.rotationSpeed = 0.02;
        this.pitchAngle = 0;
        this.rollAngle = 0;
    }

    setupControls() {
        this.keys = {
            ArrowUp: false,
            ArrowDown: false,
            ArrowLeft: false,
            ArrowRight: false,
            w: false,
            s: false
        };
        
        document.addEventListener('keydown', (e) => {
            if (this.keys.hasOwnProperty(e.key)) {
                this.keys[e.key] = true;
            }
        });
        
        document.addEventListener('keyup', (e) => {
            if (this.keys.hasOwnProperty(e.key)) {
                this.keys[e.key] = false;
            }
        });
    }

    updateAircraft(delta) {
        // Speed control
        if (this.keys.w) this.speed = Math.min(this.speed + 0.001, this.maxSpeed);
        if (this.keys.s) this.speed = Math.max(this.speed - 0.001, 0);
        
        // Movement
        if (this.speed > 0) {
            this.aircraft.translateZ(-this.speed);
            
            // Rotation controls
            if (this.keys.ArrowLeft) {
                this.rollAngle = Math.max(this.rollAngle - this.rotationSpeed, -0.2);
            }
            if (this.keys.ArrowRight) {
                this.rollAngle = Math.min(this.rollAngle + this.rotationSpeed, 0.2);
            }
            if (this.keys.ArrowUp) {
                this.pitchAngle = Math.max(this.pitchAngle - this.rotationSpeed, -0.2);
            }
            if (this.keys.ArrowDown) {
                this.pitchAngle = Math.min(this.pitchAngle + this.rotationSpeed, 0.2);
            }
            
            // Auto-leveling
            this.rollAngle *= 0.98;
            this.pitchAngle *= 0.98;
            
            // Apply rotation
            this.aircraft.rotation.set(this.pitchAngle, 0, this.rollAngle);
        }
        
        // Update camera to follow aircraft
        const cameraOffset = new THREE.Vector3(0, 3, 10);
        cameraOffset.applyQuaternion(this.aircraft.quaternion);
        this.camera.position.copy(this.aircraft.position).add(cameraOffset);
        this.camera.lookAt(this.aircraft.position);
        
        // Update HUD
        document.getElementById('speed').textContent = Math.floor(this.speed * 5000);
    }

    animate() {
        const clock = new THREE.Clock();
        const animate = () => {
            requestAnimationFrame(animate);
            
            const delta = clock.getDelta();
            this.updateAircraft(delta);
            
            this.renderer.render(this.scene, this.camera);
        };
        animate();
    }
}

// Start the game when loaded
window.addEventListener('load', () => {
    new SkyVoyager();
});