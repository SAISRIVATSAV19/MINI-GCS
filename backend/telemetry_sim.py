import random
import math
import time
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class TelemetrySimulator:
    def __init__(self):
        # Initial position (Bangalore coordinates)
        self.lat = 12.9716
        self.lon = 77.5946
        self.alt = 0.0
        self.heading = 0.0
        self.groundspeed = 0.0
        self.airspeed = 0.0
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.battery_remaining = 100
        self.last_update = time.time()
        
        # Mission state
        self.target_position = None
        self.in_mission = False
        self.home_position = (self.lat, self.lon, 0)

    def get_data(self) -> Dict[str, Any]:
        """Generate simulated telemetry data"""
        current_time = time.time()
        dt = current_time - self.last_update
        self.last_update = current_time

        # Update position based on mission or random movement
        self._update_position(dt)
        
        # Add some realistic noise
        self._add_sensor_noise()

        # Simulate battery drain
        if self.groundspeed > 0:
            self.battery_remaining = max(0, self.battery_remaining - 0.01)

        return {
            "status": "Simulated",
            "lat": self.lat,
            "lon": self.lon,
            "alt": self.alt,
            "groundspeed": self.groundspeed,
            "airspeed": self.airspeed,
            "heading": self.heading,
            "roll": self.roll,
            "pitch": self.pitch,
            "yaw": self.yaw,
            "battery_remaining": self.battery_remaining,
            "timestamp": current_time
        }

    def _update_position(self, dt: float):
        """Update drone position based on current state"""
        if self.target_position and self.in_mission:
            # Move towards target
            target_lat, target_lon, target_alt = self.target_position
            self._move_to_target(target_lat, target_lon, target_alt, dt)
        else:
            # Random exploration - simplified to prevent math errors
            self.heading = (self.heading + random.uniform(-5, 5)) % 360
            
            # Only move if above ground
            if self.alt > 1:
                # Simple movement in current heading direction
                move_amount = 0.0001 * (self.groundspeed / 10.0)
                self.lat += move_amount * random.uniform(-1, 1)
                self.lon += move_amount * random.uniform(-1, 1)
                self.groundspeed = random.uniform(8, 12)
            else:
                self.groundspeed = 0

            # Random altitude changes
            if self.alt > 5:
                self.alt += random.uniform(-0.2, 0.2)
            else:
                self.alt = max(0, self.alt + random.uniform(0, 0.5))

    def _move_to_target(self, target_lat: float, target_lon: float, target_alt: float, dt: float):
        """Move drone towards target position - simplified"""
        # Simple linear movement towards target
        lat_step = (target_lat - self.lat) * 0.1
        lon_step = (target_lon - self.lon) * 0.1
        alt_step = (target_alt - self.alt) * 0.1
        
        self.lat += lat_step
        self.lon += lon_step
        self.alt += alt_step
        
        # Update heading based on movement direction
        if abs(lon_step) > 0.000001 or abs(lat_step) > 0.000001:
            self.heading = (math.degrees(math.atan2(lon_step, lat_step))) % 360
        
        self.groundspeed = 10.0  # Constant speed during mission

        # Check if target reached (within 0.0001 degrees ~11 meters)
        distance = abs(target_lat - self.lat) + abs(target_lon - self.lon)
        alt_distance = abs(target_alt - self.alt)
        
        if distance < 0.0001 and alt_distance < 1:
            self.target_position = None
            self.in_mission = False
            logger.info("Target position reached")

    def _add_sensor_noise(self):
        """Add realistic sensor noise"""
        self.roll += random.uniform(-0.5, 0.5)
        self.pitch += random.uniform(-0.5, 0.5)
        self.yaw = self.heading + random.uniform(-1, 1)
        
        # Limit angles
        self.roll = max(-45, min(45, self.roll))
        self.pitch = max(-45, min(45, self.pitch))

    def set_target(self, lat: float, lon: float, alt: float):
        """Set target position for mission"""
        self.target_position = (lat, lon, alt)
        self.in_mission = True
        logger.info(f"Simulator target set: {lat}, {lon}, {alt}")

    def set_home(self, lat: float, lon: float, alt: float):
        """Set home position"""
        self.home_position = (lat, lon, alt)
        logger.info(f"Simulator home set: {lat}, {lon}, {alt}")