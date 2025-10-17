import logging

logger = logging.getLogger(__name__)

class MissionController:
    def __init__(self):
        self.home_position = None
        self.mission_waypoints = []
        self.current_mission_index = 0
        self.mission_active = False

    def set_home_position(self, lat, lon, alt):
        """Set home position for RTH"""
        self.home_position = {'lat': lat, 'lon': lon, 'alt': alt}
        logger.info(f"Home position set: {self.home_position}")

    def add_waypoint(self, lat, lon, alt):
        """Add waypoint to mission"""
        self.mission_waypoints.append({'lat': lat, 'lon': lon, 'alt': alt})
        logger.info(f"Waypoint added: {lat}, {lon}, {alt}")

    def clear_mission(self):
        """Clear mission waypoints"""
        self.mission_waypoints.clear()
        self.mission_active = False
        self.current_mission_index = 0
        logger.info("Mission cleared")

mission_controller = MissionController()

def handle_command(payload, mav_handler=None):
    """
    Handle commands from frontend
    payload: dict with keys e.g. {"command": "takeoff", "alt": 20}
    mav_handler: optional MAVLinkHandler to send actual mavlink commands
    """
    cmd = payload.get("command")
    
    try:
        if cmd == "takeoff":
            alt = float(payload.get("alt", 10))
            logger.info(f"[CMD] Takeoff requested to {alt} m")
            
            if mav_handler and mav_handler.connected:
                # Send actual MAVLink takeoff command
                mav_handler.send_takeoff(alt)
                return {"status": "success", "msg": f"Takeoff command sent to {alt}m"}
            else:
                # Simulated takeoff
                return {"status": "success", "msg": f"Takeoff to {alt} simulated"}

        elif cmd == "moveto":
            lat = float(payload.get("lat"))
            lon = float(payload.get("lon"))
            alt = float(payload.get("alt", 10))
            logger.info(f"[CMD] MoveTo requested: lat={lat}, lon={lon}, alt={alt}")
            
            if mav_handler and mav_handler.connected:
                mav_handler.send_goto_position(lat, lon, alt)
                return {"status": "success", "msg": "MoveTo command sent"}
            else:
                # In simulation, we would update the target
                from app import telemetry_sim
                if telemetry_sim:
                    telemetry_sim.set_target(lat, lon, alt)
                return {"status": "success", "msg": "MoveTo simulated"}

        elif cmd == "rth":
            logger.info("[CMD] Return-To-Home requested")
            
            if mission_controller.home_position:
                home = mission_controller.home_position
                if mav_handler and mav_handler.connected:
                    mav_handler.send_goto_position(home['lat'], home['lon'], home['alt'])
                    return {"status": "success", "msg": "RTH command sent"}
                else:
                    # In simulation, set target to home
                    from app import telemetry_sim
                    if telemetry_sim:
                        telemetry_sim.set_target(home['lat'], home['lon'], home['alt'])
                    return {"status": "success", "msg": "RTH simulated"}
            else:
                return {"status": "error", "msg": "Home position not set"}

        elif cmd == "set_home":
            lat = float(payload.get("lat", 0))
            lon = float(payload.get("lon", 0))
            alt = float(payload.get("alt", 0))
            mission_controller.set_home_position(lat, lon, alt)
            return {"status": "success", "msg": f"Home position set to {lat}, {lon}, {alt}"}

        elif cmd == "add_waypoint":
            lat = float(payload.get("lat"))
            lon = float(payload.get("lon"))
            alt = float(payload.get("alt", 10))
            mission_controller.add_waypoint(lat, lon, alt)
            return {"status": "success", "msg": f"Waypoint added: {lat}, {lon}, {alt}"}

        elif cmd == "start_mission":
            if mission_controller.mission_waypoints:
                mission_controller.mission_active = True
                mission_controller.current_mission_index = 0
                logger.info("[CMD] Mission started")
                return {"status": "success", "msg": "Mission started"}
            else:
                return {"status": "error", "msg": "No waypoints in mission"}

        elif cmd == "switch_mode":
            mode = payload.get("mode", "SIMULATION")
            return {"status": "success", "msg": f"Switched to {mode} mode"}

        else:
            logger.warning(f"[CMD] Unknown command: {cmd}")
            return {"status": "error", "msg": f"Unknown command: {cmd}"}

    except Exception as e:
        logger.error(f"[CMD] Error processing command {cmd}: {e}")
        return {"status": "error", "msg": f"Command error: {str(e)}"}