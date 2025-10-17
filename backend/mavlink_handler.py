import time
import logging
import math
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class MAVLinkHandler:
    def __init__(self, connection_string="udp:127.0.0.1:14550", timeout=5):
        self.conn_str = connection_string
        self.timeout = timeout
        self.master = None
        self.connected = False
        self.last_heartbeat = 0
        
    def connect(self) -> bool:
        """Connect to MAVLink source"""
        try:
            logger.info(f"Connecting to {self.conn_str}...")
            
            # Try to import pymavlink
            try:
                from pymavlink import mavutil
            except ImportError:
                logger.error("pymavlink not installed. Install with: pip install pymavlink")
                return False
                
            self.master = mavutil.mavlink_connection(self.conn_str)
            
            # Wait for heartbeat
            logger.info("Waiting for heartbeat...")
            heartbeat = self.master.wait_heartbeat(timeout=self.timeout)
            
            if heartbeat:
                self.connected = True
                self.last_heartbeat = time.time()
                logger.info("✓ Connected to SITL - Heartbeat received")
                return True
            else:
                logger.error("✗ No heartbeat received from SITL")
                return False
                
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            self.connected = False
            return False

    def get_telemetry(self) -> Optional[Dict[str, Any]]:
        """Get telemetry data from MAVLink"""
        if not self.connected or not self.master:
            return None

        try:
            telemetry_data = {
                'status': 'Connected',
                'timestamp': time.time()
            }
            
            # Process available messages for short time
            start_time = time.time()
            while time.time() - start_time < 0.1:  # 100ms
                msg = self.master.recv_match(blocking=False, timeout=0.01)
                if not msg:
                    break
                    
                self._process_message(msg, telemetry_data)
            
            # Check connection status
            if time.time() - self.last_heartbeat > 5:
                logger.warning("No recent heartbeat")
                self.connected = False
                return None
                
            return telemetry_data
            
        except Exception as e:
            logger.error(f"Error reading telemetry: {e}")
            self.connected = False
            return None

    def _process_message(self, msg, telemetry_data):
        """Process MAVLink message"""
        msg_type = msg.get_type()
        
        try:
            if msg_type == "HEARTBEAT":
                self.last_heartbeat = time.time()
                telemetry_data['status'] = 'Connected'
                
            elif msg_type == "GLOBAL_POSITION_INT":
                telemetry_data.update({
                    'lat': msg.lat / 1e7,
                    'lon': msg.lon / 1e7,
                    'alt': msg.alt / 1000.0,
                    'relative_alt': msg.relative_alt / 1000.0,
                    'heading': getattr(msg, 'hdg', 0) / 100.0
                })
                
            elif msg_type == "VFR_HUD":
                telemetry_data.update({
                    'airspeed': getattr(msg, 'airspeed', 0),
                    'groundspeed': getattr(msg, 'groundspeed', 0),
                    'heading': getattr(msg, 'heading', 0),
                    'throttle': getattr(msg, 'throttle', 0)
                })
                
            elif msg_type == "ATTITUDE":
                telemetry_data.update({
                    'roll': math.degrees(getattr(msg, 'roll', 0)),
                    'pitch': math.degrees(getattr(msg, 'pitch', 0)),
                    'yaw': math.degrees(getattr(msg, 'yaw', 0))
                })
                
            elif msg_type == "SYS_STATUS":
                telemetry_data['battery_remaining'] = getattr(msg, 'battery_remaining', 100)
                
        except Exception as e:
            logger.warning(f"Error processing {msg_type}: {e}")

    def send_takeoff(self, altitude: float):
        """Send takeoff command"""
        if self.connected and self.master:
            try:
                from pymavlink import mavutil
                self.master.mav.command_long_send(
                    self.master.target_system, self.master.target_component,
                    mavutil.mavlink.MAV_CMD_NAV_TAKEOFF, 0,
                    0, 0, 0, 0, 0, 0, altitude
                )
                logger.info(f"Takeoff command sent to {altitude}m")
                return True
            except Exception as e:
                logger.error(f"Error sending takeoff: {e}")
        return False

    def close(self):
        """Close connection"""
        try:
            if self.master:
                self.master.close()
        except:
            pass
        finally:
            self.connected = False