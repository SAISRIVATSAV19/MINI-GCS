from flask import Flask, send_from_directory
from flask_socketio import SocketIO, emit
import threading
import time
import logging
import sys
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", logger=False, engineio_logger=False)

# Global state
current_mode = "SIMULATION"
connected_to_sitl = False
telemetry_sim = None
mav_handler = None

def init_components():
    """Initialize components"""
    global telemetry_sim, mav_handler
    try:
        from telemetry_sim import TelemetrySimulator
        telemetry_sim = TelemetrySimulator()
        logger.info("Telemetry simulator initialized")
    except Exception as e:
        logger.error(f"Failed to initialize telemetry simulator: {e}")
    
    try:
        from mavlink_handler import MAVLinkHandler
        mav_handler = MAVLinkHandler(connection_string="udp:127.0.0.1:14550")
        logger.info("MAVLink handler initialized")
    except Exception as e:
        logger.error(f"Failed to initialize MAVLink handler: {e}")

def init_mavlink_connection():
    """Initialize MAVLink connection to SITL"""
    global connected_to_sitl
    if not mav_handler:
        logger.error("MAVLink handler not initialized")
        return
        
    try:
        logger.info("Attempting to connect to SITL...")
        if mav_handler.connect():
            connected_to_sitl = True
            logger.info("Successfully connected to SITL")
        else:
            logger.warning("Failed to connect to SITL, using simulation mode")
            connected_to_sitl = False
    except Exception as e:
        logger.error(f"SITL connection error: {e}")
        connected_to_sitl = False

def get_telemetry_data():
    """Get telemetry data from appropriate source"""
    global connected_to_sitl
    
    if connected_to_sitl and current_mode == "SITL" and mav_handler:
        try:
            data = mav_handler.get_telemetry()
            if data:
                return data
            else:
                connected_to_sitl = False
                return telemetry_sim.get_data() if telemetry_sim else get_fallback_data()
        except Exception as e:
            logger.error(f"MAVLink telemetry error: {e}")
            connected_to_sitl = False
            return telemetry_sim.get_data() if telemetry_sim else get_fallback_data()
    else:
        return telemetry_sim.get_data() if telemetry_sim else get_fallback_data()

def get_fallback_data():
    """Fallback telemetry data"""
    return {
        "status": "Simulated",
        "lat": 12.9716,
        "lon": 77.5946,
        "alt": 50.0,
        "groundspeed": 10.0,
        "heading": 0.0,
        "roll": 0.0,
        "pitch": 0.0,
        "yaw": 0.0,
        "battery_remaining": 100,
        "timestamp": time.time()
    }

def telemetry_broadcast():
    """Continuously broadcast telemetry data to the frontend"""
    logger.info("Starting telemetry broadcast thread")
    
    while True:
        try:
            data = get_telemetry_data()
            if data:
                socketio.emit('telemetry', data)
                socketio.emit('connection_status', {
                    'sitl_connected': connected_to_sitl,
                    'mode': current_mode,
                    'status': 'connected'
                })
            time.sleep(0.5)  # 2Hz update rate
        except Exception as e:
            logger.error(f"Telemetry broadcast error: {e}")
            time.sleep(1)

# Serve static files
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('../frontend', filename)

# Health check
@app.route('/health')
def health_check():
    return {
        "status": "healthy", 
        "mode": current_mode,
        "sitl_connected": connected_to_sitl
    }

# WebSocket events
@socketio.on('connect')
def handle_connect():
    logger.info("Frontend connected")
    emit('status', {
        'message': 'Connected to backend',
        'mode': current_mode,
        'sitl_connected': connected_to_sitl
    })

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Frontend disconnected")

@socketio.on('command')
def handle_command(data):
    """Handle commands from frontend"""
    try:
        logger.info(f"Received command: {data}")
        from command_handler import handle_command as process_command
        result = process_command(data, mav_handler if connected_to_sitl else None)
        emit('command_response', result)
        
        if data.get('command') == 'switch_mode':
            global current_mode
            current_mode = data.get('mode', 'SIMULATION')
            logger.info(f"Switched to {current_mode} mode")
            
    except Exception as e:
        logger.error(f"Command handling error: {e}")
        emit('command_response', {'status': 'error', 'msg': str(e)})

@socketio.on('connect_sitl')
def handle_connect_sitl():
    """Handle manual SITL connection request"""
    try:
        init_mavlink_connection()
        emit('sitl_connection_result', {
            'success': connected_to_sitl,
            'message': 'Connected to SITL' if connected_to_sitl else 'Failed to connect to SITL'
        })
    except Exception as e:
        logger.error(f"SITL connection error: {e}")
        emit('sitl_connection_result', {'success': False, 'message': str(e)})

if __name__ == '__main__':
    logger.info("Initializing Mini GCS Application...")
    
    # Initialize components
    init_components()
    
    # Try to connect to SITL
    def try_connect_sitl():
        time.sleep(2)
        init_mavlink_connection()
    
    sitl_thread = threading.Thread(target=try_connect_sitl, daemon=True)
    sitl_thread.start()
    
    # Start telemetry broadcasting
    telemetry_thread = threading.Thread(target=telemetry_broadcast, daemon=True)
    telemetry_thread.start()
    
    logger.info("Mini GCS Backend starting on http://localhost:5000")
    logger.info("Access the application at: http://localhost:5000")
    
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Application error: {e}")