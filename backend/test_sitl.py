import time
from pymavlink import mavutil

def test_sitl_connection():
    print("Testing SITL connection on UDP 127.0.0.1:14550...")
    
    try:
        # Connect to SITL
        master = mavutil.mavlink_connection('udp:127.0.0.1:14550')
        
        # Wait for heartbeat
        print("Waiting for heartbeat from SITL...")
        master.wait_heartbeat(timeout=10)
        print(" SUCCESS: Heartbeat received from SITL!")
        
        # Print system info
        print(f"Connected to system {master.target_system}, component {master.target_component}")
        
        # Request data streams
        print("Requesting data streams...")
        # Request at 5 Hz
        master.mav.request_data_stream_send(
            master.target_system,
            master.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_POSITION,
            5, # Hz
            1 # start
        )
        master.mav.request_data_stream_send(
            master.target_system,
            master.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_EXTRA1,
            5, # Hz
            1
        )
        master.mav.request_data_stream_send(
            master.target_system,
            master.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_EXTRA2,
            5, # Hz
            1
        )
        master.mav.request_data_stream_send(
            master.target_system,
            master.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_EXTRA3,
            5, # Hz
            1
        )
        
        # Listen for messages for 10 seconds
        print("Listening for MAVLink messages for 10 seconds...")
        start_time = time.time()
        message_count = 0
        message_types = set()
        
        while time.time() - start_time < 10:
            msg = master.recv_match(blocking=False, timeout=0.1)
            if msg:
                message_count += 1
                message_types.add(msg.get_type())
                if message_count <= 10:  # Print first 10 messages
                    print(f"  {msg.get_type()}: {msg}")
            
        print(f"\n Received {message_count} messages")
        print(f" Message types: {', '.join(sorted(message_types))}")
        
        master.close()
        return True
        
    except Exception as e:
        print(f" FAILED: {e}")
        print("Make sure Mission Planner SITL is running")
        return False

if __name__ == "__main__":
    test_sitl_connection()