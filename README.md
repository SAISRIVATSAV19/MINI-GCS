The Mini Ground Control Station (Mini GCS) is a cross-platform desktop application designed to simulate and visualize real-time drone telemetry data. It integrates a Flask-based backend with MAVLink communication to receive and process telemetry messages from ArduPilot SITL (Software In The Loop), including HEARTBEAT, GLOBAL_POSITION_INT, VFR_HUD, and ATTITUDE messages. These messages provide critical flight parameters such as GPS position, altitude, airspeed, heading, and attitude, which are broadcast to the frontend in real time via Flask-SocketIO WebSockets. The frontend, built with HTML, CSS, and JavaScript, utilizes CesiumJS for 3D geospatial visualization, dynamically updating the drone’s position, orientation, and flight trajectory on an interactive globe. The interface also features a telemetry dashboard displaying live metrics like speed, altitude, throttle, roll, and pitch, along with connection status monitoring and mission control options. Users can simulate drone commands such as takeoff, movement to a target position, and return-to-home (RTH), mimicking real-world GCS operations. The application follows a modular, scalable architecture emphasizing clean code, separation of concerns, and robust error handling for connection or data interruptions. Logging mechanisms ensure transparency during telemetry updates, while the Dockerized deployment setup guarantees consistency across environments. Overall, Mini GCS demonstrates a practical understanding of real-time systems, drone communication protocols, and interactive geospatial visualization using modern full-stack development principles.


# How to run the project

# 1. Navigate to project
cd mini-gcs/backend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start backend
python app.py

# 4. Open browser to:
# http://localhost:5000