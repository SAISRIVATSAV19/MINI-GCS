// Connect to Flask WebSocket
const socket = io();

// Global variables
let viewer;
let droneEntity;
let waypointEntities = [];
let homeEntity = null;
let currentTelemetry = {};
let missionWaypoints = [];
let connectionStatus = 'disconnected';

// Initialize Cesium viewer
function initCesium() {
    try {
        
         Cesium.Ion.defaultAccessToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJjYTI5ZDJlYS05ZGY3LTQ1M2QtODVmOC0wODMwZjIyYWRkMjkiLCJpZCI6MzQ5NTUzLCJpYXQiOjE3NjA3MTEzNjJ9.iD825zZoiTJodt-dWz9U7YhWROK8zJ44Zs1IyQJURAg';
        
        viewer = new Cesium.Viewer("cesiumContainer", {
            terrain: Cesium.Terrain.fromWorldTerrain(),
            animation: false,
            timeline: false,
            homeButton: false,
            geocoder: false,
            baseLayerPicker: true,
            sceneModePicker: true,
            navigationHelpButton: false,
            fullscreenButton: true,
            infoBox: false,
            selectionIndicator: false,
            shadows: false,
            shouldAnimate: true
        });

        // Set initial view (Bangalore)
        viewer.camera.setView({
            destination: Cesium.Cartesian3.fromDegrees(77.5946, 12.9716, 5000),
            orientation: {
                heading: 0,
                pitch: -Math.PI / 4,
                roll: 0
            }
        });

        // Create drone entity
        droneEntity = viewer.entities.add({
            name: "Drone",
            position: Cesium.Cartesian3.fromDegrees(77.5946, 12.9716, 50),
            model: {
                uri: "https://cesium.com/downloads/cesiumjs/releases/1.119/Build/Cesium/Assets/Models/CesiumAir/CesiumAir.glb",
                scale: 5.0,
                minimumPixelSize: 64
            },
            label: {
                text: "Drone (Simulated)",
                font: "14pt monospace",
                style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                outlineWidth: 2,
                verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
                pixelOffset: new Cesium.Cartesian2(0, -40),
                fillColor: Cesium.Color.CYAN,
                outlineColor: Cesium.Color.BLACK
            }
        });

        // Create home position
        homeEntity = viewer.entities.add({
            name: "Home",
            position: Cesium.Cartesian3.fromDegrees(77.5946, 12.9716, 0),
            point: {
                pixelSize: 10,
                color: Cesium.Color.YELLOW,
                outlineColor: Cesium.Color.BLACK,
                outlineWidth: 2
            },
            label: {
                text: "Home",
                font: "12pt monospace",
                style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                outlineWidth: 2,
                verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
                pixelOffset: new Cesium.Cartesian2(0, -30),
                fillColor: Cesium.Color.YELLOW,
                outlineColor: Cesium.Color.BLACK
            }
        });

        console.log("✅ Cesium viewer initialized successfully");
        
    } catch (error) {
        console.error("❌ Failed to initialize Cesium:", error);
        // Fallback: Show basic map without 3D terrain
        initBasicMap();
    }
}

// Fallback basic map initialization
function initBasicMap() {
    try {
        viewer = new Cesium.Viewer("cesiumContainer", {
            terrainProvider: new Cesium.EllipsoidTerrainProvider(),
            animation: false,
            timeline: false,
            homeButton: false,
            geocoder: false,
            baseLayerPicker: false,
            sceneModePicker: false,
            navigationHelpButton: false,
            fullscreenButton: true,
            infoBox: false,
            selectionIndicator: false
        });

        // Set initial view
        viewer.camera.setView({
            destination: Cesium.Cartesian3.fromDegrees(77.5946, 12.9716, 500000),
            orientation: {
                heading: 0,
                pitch: -Math.PI / 2,
                roll: 0
            }
        });

        // Create simple drone entity
        droneEntity = viewer.entities.add({
            name: "Drone",
            position: Cesium.Cartesian3.fromDegrees(77.5946, 12.9716, 50),
            point: {
                pixelSize: 15,
                color: Cesium.Color.RED,
                outlineColor: Cesium.Color.WHITE,
                outlineWidth: 2
            },
            label: {
                text: "Drone (Simulated)",
                font: "14pt monospace",
                style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                outlineWidth: 2,
                verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
                pixelOffset: new Cesium.Cartesian2(0, -20),
                fillColor: Cesium.Color.CYAN,
                outlineColor: Cesium.Color.BLACK
            }
        });

        // Create home position
        homeEntity = viewer.entities.add({
            name: "Home",
            position: Cesium.Cartesian3.fromDegrees(77.5946, 12.9716, 0),
            point: {
                pixelSize: 10,
                color: Cesium.Color.YELLOW,
                outlineColor: Cesium.Color.BLACK,
                outlineWidth: 2
            },
            label: {
                text: "Home",
                font: "12pt monospace",
                style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                outlineWidth: 2,
                verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
                pixelOffset: new Cesium.Cartesian2(0, -15),
                fillColor: Cesium.Color.YELLOW,
                outlineColor: Cesium.Color.BLACK
            }
        });

        console.log("✅ Basic map initialized successfully");
        
    } catch (error) {
        console.error("❌ Failed to initialize basic map:", error);
        document.getElementById('cesiumContainer').innerHTML = 
            '<div style="color: white; padding: 20px; text-align: center; background: #333;">' +
            '<h3>🌍 Drone Telemetry Map</h3>' +
            '<p>Map initialization failed. Telemetry data will still work.</p>' +
            '</div>';
    }
}

// Update telemetry display
function updateTelemetryDisplay(data) {
    try {
        document.getElementById("lat").textContent = data.lat?.toFixed(6) || "--";
        document.getElementById("lon").textContent = data.lon?.toFixed(6) || "--";
        document.getElementById("alt").textContent = data.alt?.toFixed(2) || "--";
        document.getElementById("speed").textContent = data.groundspeed?.toFixed(2) || "--";
        document.getElementById("heading").textContent = data.heading?.toFixed(1) || "--";
        document.getElementById("battery").textContent = data.battery_remaining?.toFixed(0) || "--";
        document.getElementById("roll").textContent = data.roll?.toFixed(1) || "--";
        document.getElementById("pitch").textContent = data.pitch?.toFixed(1) || "--";
        
        currentTelemetry = data;
    } catch (error) {
        console.error("Error updating telemetry display:", error);
    }
}

// Update drone position on map
function updateDronePosition(data) {
    if (!data.lat || !data.lon || !data.alt) return;

    try {
        const position = Cesium.Cartesian3.fromDegrees(data.lon, data.lat, data.alt);
        
        // Update position
        droneEntity.position = position;
        
        // Update orientation if we have heading data
        if (data.heading !== undefined) {
            const heading = Cesium.Math.toRadians(data.heading);
            droneEntity.orientation = Cesium.Transforms.headingPitchRollQuaternion(
                position,
                new Cesium.HeadingPitchRoll(heading, 0, 0)
            );
        }

        // Update label
        const status = data.status || 'Simulated';
        droneEntity.label.text = `Drone (${data.alt?.toFixed(0) || 0}m) - ${status}`;
        
    } catch (error) {
        console.error("Error updating drone position:", error);
    }
}

// Add waypoint to map
function addWaypoint(lat, lon, alt, index) {
    try {
        const position = Cesium.Cartesian3.fromDegrees(lon, lat, alt);
        
        const waypointEntity = viewer.entities.add({
            name: `Waypoint ${index + 1}`,
            position: position,
            point: {
                pixelSize: 8,
                color: Cesium.Color.BLUE,
                outlineColor: Cesium.Color.WHITE,
                outlineWidth: 2
            },
            label: {
                text: `WP${index + 1}`,
                font: "12pt monospace",
                style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                outlineWidth: 2,
                verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
                pixelOffset: new Cesium.Cartesian2(0, -15),
                fillColor: Cesium.Color.CYAN,
                outlineColor: Cesium.Color.BLACK
            }
        });

        waypointEntities.push(waypointEntity);
        updateWaypointsList();
    } catch (error) {
        console.error("Error adding waypoint:", error);
    }
}

// Clear all waypoints
function clearWaypoints() {
    try {
        waypointEntities.forEach(entity => {
            try {
                viewer.entities.remove(entity);
            } catch (e) {
                console.error("Error removing waypoint:", e);
            }
        });
        waypointEntities = [];
        missionWaypoints = [];
        updateWaypointsList();
    } catch (error) {
        console.error("Error clearing waypoints:", error);
    }
}

// Update waypoints list display
function updateWaypointsList() {
    const waypointsList = document.getElementById('waypointsList');
    
    if (missionWaypoints.length === 0) {
        waypointsList.innerHTML = '<p>No waypoints added</p>';
        return;
    }

    waypointsList.innerHTML = missionWaypoints.map((wp, index) => `
        <div class="waypoint-item">
            <strong>WP${index + 1}:</strong> ${wp.lat.toFixed(6)}, ${wp.lon.toFixed(6)}, ${wp.alt}m
        </div>
    `).join('');
}

// Show command feedback
function showFeedback(message, type = 'info') {
    const feedback = document.getElementById('commandFeedback');
    feedback.textContent = message;
    feedback.className = `feedback ${type}`;
    
    setTimeout(() => {
        feedback.textContent = '';
        feedback.className = 'feedback';
    }, 5000);
}

// Update connection status display
function updateConnectionStatus(data = {}) {
    const statusText = document.getElementById('statusText');
    const modeText = document.getElementById('modeText');
    const sitlStatus = document.getElementById('sitlStatus');
    
    if (connectionStatus === 'connected') {
        statusText.className = 'connected';
        statusText.textContent = 'Connected';
        modeText.textContent = data.mode || 'SIMULATION';
        sitlStatus.textContent = data.sitl_connected ? 'Connected' : 'Not Connected';
        sitlStatus.className = data.sitl_connected ? 'connected' : 'disconnected';
    } else {
        statusText.className = 'disconnected';
        statusText.textContent = 'Disconnected';
        modeText.textContent = 'UNKNOWN';
        sitlStatus.textContent = 'Unknown';
        sitlStatus.className = 'disconnected';
    }
}

// Socket event handlers
socket.on("connect", () => {
    console.log("✅ Connected to backend");
    connectionStatus = 'connected';
    updateConnectionStatus();
    showFeedback('Connected to backend', 'success');
});

socket.on("disconnect", () => {
    console.log("❌ Disconnected from backend");
    connectionStatus = 'disconnected';
    updateConnectionStatus();
    showFeedback('Disconnected from backend', 'error');
});

socket.on("telemetry", (data) => {
    console.log("📡 Received telemetry:", data);
    updateTelemetryDisplay(data);
    updateDronePosition(data);
});

socket.on("connection_status", (data) => {
    updateConnectionStatus(data);
});

socket.on("command_response", (data) => {
    console.log("📝 Command response:", data);
    showFeedback(data.msg, data.status === 'success' ? 'success' : 'error');
});

socket.on("sitl_connection_result", (data) => {
    console.log("🔌 SITL connection result:", data);
    showFeedback(data.message, data.success ? 'success' : 'error');
});

socket.on("connect_error", (error) => {
    console.error("❌ Connection error:", error);
    showFeedback('Failed to connect to backend. Make sure backend is running on port 5000.', 'error');
});

// Setup event listeners
function setupEventListeners() {
    // Connection controls
    document.getElementById('connectSitlBtn').addEventListener('click', () => {
        socket.emit('connect_sitl');
    });
    
    document.getElementById('simulationModeBtn').addEventListener('click', () => {
        socket.emit('command', { command: 'switch_mode', mode: 'SIMULATION' });
    });

    // Basic commands
    document.getElementById('takeoffBtn').addEventListener('click', () => {
        const alt = parseFloat(document.getElementById('takeoffAlt').value);
        if (isNaN(alt) || alt < 0) {
            showFeedback('Please enter a valid altitude', 'error');
            return;
        }
        socket.emit('command', { command: 'takeoff', alt: alt });
    });
    
    document.getElementById('rthBtn').addEventListener('click', () => {
        socket.emit('command', { command: 'rth' });
    });

    document.getElementById('armBtn').addEventListener('click', () => {
        socket.emit('command', { command: 'arm' });
    });

    // Move to position
    document.getElementById('moveToBtn').addEventListener('click', () => {
        const lat = parseFloat(document.getElementById('targetLat').value);
        const lon = parseFloat(document.getElementById('targetLon').value);
        const alt = parseFloat(document.getElementById('targetAlt').value);
        
        if (isNaN(lat) || isNaN(lon) || isNaN(alt)) {
            showFeedback('Please enter valid coordinates', 'error');
            return;
        }
        
        socket.emit('command', { command: 'moveto', lat: lat, lon: lon, alt: alt });
    });

    // Mission planning
    document.getElementById('addWaypointBtn').addEventListener('click', () => {
        const lat = parseFloat(document.getElementById('targetLat').value);
        const lon = parseFloat(document.getElementById('targetLon').value);
        const alt = parseFloat(document.getElementById('targetAlt').value);
        
        if (isNaN(lat) || isNaN(lon) || isNaN(alt)) {
            showFeedback('Please enter valid coordinates', 'error');
            return;
        }
        
        missionWaypoints.push({ lat, lon, alt });
        addWaypoint(lat, lon, alt, missionWaypoints.length - 1);
        socket.emit('command', { command: 'add_waypoint', lat: lat, lon: lon, alt: alt });
        showFeedback(`Waypoint ${missionWaypoints.length} added`, 'success');
    });
    
    document.getElementById('startMissionBtn').addEventListener('click', () => {
        if (missionWaypoints.length === 0) {
            showFeedback('No waypoints to start mission', 'error');
            return;
        }
        socket.emit('command', { command: 'start_mission' });
    });
    
    document.getElementById('clearMissionBtn').addEventListener('click', () => {
        clearWaypoints();
        socket.emit('command', { command: 'clear_mission' });
        showFeedback('Mission cleared', 'info');
    });
}

// Initialize application
document.addEventListener('DOMContentLoaded', function() {
    console.log("🚀 Initializing Mini GCS Frontend...");
    
    // Initialize Cesium
    initCesium();
    
    // Setup event listeners
    setupEventListeners();
    
    console.log("✅ Mini GCS Frontend initialized successfully");
    
    // Set initial home position
    setTimeout(() => {
        socket.emit('command', { 
            command: 'set_home', 
            lat: 12.9716, 
            lon: 77.5946, 
            alt: 0 
        });
    }, 1000);
});

// Handle window resize
window.addEventListener('resize', function() {
    if (viewer) {
        viewer.resize();
    }
});