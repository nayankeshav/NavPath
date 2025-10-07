from flask import Flask, render_template, jsonify, request
import json
import random
import threading
import time
from datetime import datetime, timedelta
from collections import defaultdict

app = Flask(__name__)

# Team Information
TEAM_INFO = {
    'project_name': 'NavPath',
    'tagline': 'Smart Bus Tracking System',
    'team_members': [
        'Nayan Keshav',
        'Mohammed Amaan', 
        'Mohammed Rabeeh',
        'Meenakshi PS',
        'Rifaah',
        'Nithya Raj',
        'Nandhakishor V'
    ],
    'college': 'College Fest 2025',
    'description': 'Redefining Public Transport in Kasaragod'
}

# Kasaragod locations
LOCATIONS = {
    'KSGD_Central': {'lat': 12.4996, 'lng': 74.9890, 'name': 'Kasaragod Central'},
    'Bekal_Fort': {'lat': 12.3949, 'lng': 75.0313, 'name': 'Bekal Fort'},
    'Kanhangad': {'lat': 12.3072, 'lng': 75.1068, 'name': 'Kanhangad Town'},
    'Nileshwar': {'lat': 12.2593, 'lng': 75.1373, 'name': 'Nileshwar'},
    'Manjeswar': {'lat': 12.7133, 'lng': 74.8867, 'name': 'Manjeswar'},
    'Kumbala': {'lat': 12.5976, 'lng': 74.9905, 'name': 'Kumbala'},
    'Uppala': {'lat': 12.8087, 'lng': 74.8628, 'name': 'Uppala'},
    'Bedradka': {'lat': 12.5389, 'lng': 75.0150, 'name': 'Bedradka'},
    'Mulleria': {'lat': 12.6578, 'lng': 74.9989, 'name': 'Mulleria'}
}

# Simplified bus routes
BUS_ROUTES = {
    'BUS_1': {
        'name': 'Bus 1 - City Route',
        'route': ['KSGD_Central', 'Bedradka', 'Kumbala', 'Kanhangad', 'Bekal_Fort'],
        'current_location': 0,
        'capacity': 40,
        'current_passengers': 0,
        'speed': 1,
        'direction': 1,
        'schedule': '06:00-22:00',
        'color': '#FF6B6B',
        'type': 'Regular'
    },
    'BUS_2': {
        'name': 'Bus 2 - Coastal Route',
        'route': ['Manjeswar', 'Uppala', 'KSGD_Central', 'Kumbala', 'Nileshwar'],
        'current_location': 0,
        'capacity': 35,
        'current_passengers': 0,
        'speed': 1,
        'direction': 1,
        'schedule': '05:30-21:30',
        'color': '#4ECDC4',
        'type': 'Regular'
    },
    'BUS_3': {
        'name': 'Bus 3 - Local Service',
        'route': ['Kanhangad', 'Bedradka', 'Kumbala', 'KSGD_Central'],
        'current_location': 0,
        'capacity': 30,
        'current_passengers': 0,
        'speed': 1,
        'direction': 1,
        'schedule': '06:15-22:15',
        'color': '#45B7D1',
        'type': 'Mini Bus'
    },
    'BUS_4': {
        'name': 'Bus 4 - Express Route',
        'route': ['Uppala', 'Mulleria', 'KSGD_Central', 'Kanhangad', 'Bekal_Fort'],
        'current_location': 0,
        'capacity': 45,
        'current_passengers': 0,
        'speed': 1,
        'direction': 1,
        'schedule': '05:45-21:45',
        'color': '#96CEB4',
        'type': 'Express'
    }
}

class BusTracker:
    def __init__(self):
        self.buses = BUS_ROUTES.copy()
        self.history = defaultdict(list)
        self.simulation_running = False
        
    def start_simulation(self):
        self.simulation_running = True
        threading.Thread(target=self._simulate_movement, daemon=True).start()
        
    def _simulate_movement(self):
        while self.simulation_running:
            for bus_id, bus in self.buses.items():
                # Simulate passenger changes
                passenger_change = random.randint(-3, 5)
                bus['current_passengers'] = max(0, min(
                    bus['capacity'], 
                    bus['current_passengers'] + passenger_change
                ))
                
                # Move bus
                current_idx = bus['current_location']
                route_length = len(bus['route'])
                
                # Reverse direction at route ends
                if current_idx + bus['speed'] * bus['direction'] >= route_length:
                    bus['direction'] = -1
                elif current_idx + bus['speed'] * bus['direction'] < 0:
                    bus['direction'] = 1
                
                bus['current_location'] += bus['speed'] * bus['direction']
                bus['current_location'] = max(0, min(route_length - 1, bus['current_location']))
                
                # Record history
                self.history[bus_id].append({
                    'timestamp': datetime.now().isoformat(),
                    'passengers': bus['current_passengers'],
                    'location': bus['route'][int(bus['current_location'])],
                    'occupancy_rate': (bus['current_passengers'] / bus['capacity']) * 100
                })
                
                # Keep only last 100 records
                if len(self.history[bus_id]) > 100:
                    self.history[bus_id] = self.history[bus_id][-100:]
            
            time.sleep(5)  # Update every 5 seconds
    
    def get_bus_status(self, bus_id):
        bus = self.buses[bus_id]
        current_loc_idx = int(bus['current_location'])
        current_loc = bus['route'][current_loc_idx]
        
        return {
            'id': bus_id,
            'name': bus['name'],
            'current_location': LOCATIONS[current_loc],
            'location_name': LOCATIONS[current_loc]['name'],
            'current_passengers': bus['current_passengers'],
            'capacity': bus['capacity'],
            'occupancy_rate': (bus['current_passengers'] / bus['capacity']) * 100,
            'next_stop': self._get_next_stop(bus_id),
            'color': bus['color'],
            'route': [LOCATIONS[point] for point in bus['route']],
            'type': bus['type'],
            'schedule': bus['schedule']
        }
    
    def _get_next_stop(self, bus_id):
        bus = self.buses[bus_id]
        current_idx = bus['current_location']
        next_idx = current_idx + bus['speed'] * bus['direction']
        
        if 0 <= next_idx < len(bus['route']):
            return LOCATIONS[bus['route'][int(next_idx)]]['name']
        return "Route End"
    
    def get_recommendation(self, start_point, end_point):
        """Get bus recommendation based on crowd levels"""
        suitable_buses = []
        
        for bus_id, bus in self.buses.items():
            route = bus['route']
            
            try:
                start_idx = route.index(start_point)
                end_idx = route.index(end_point)
            except ValueError:
                continue
            
            # Check if route direction is correct
            if (bus['direction'] == 1 and start_idx < end_idx) or \
               (bus['direction'] == -1 and start_idx > end_idx):
                
                occupancy_rate = (bus['current_passengers'] / bus['capacity']) * 100
                estimated_time = abs(end_idx - start_idx) * 3  # 3 minutes per stop
                
                suitable_buses.append({
                    'bus_id': bus_id,
                    'bus_name': bus['name'],
                    'occupancy_rate': occupancy_rate,
                    'current_passengers': bus['current_passengers'],
                    'capacity': bus['capacity'],
                    'estimated_time': estimated_time,
                    'crowd_level': self._get_crowd_level(occupancy_rate),
                    'color': bus['color'],
                    'type': bus['type']
                })
        
        # Sort by occupancy rate (least crowded first)
        suitable_buses.sort(key=lambda x: x['occupancy_rate'])
        
        return suitable_buses
    
    def _get_crowd_level(self, occupancy_rate):
        if occupancy_rate < 40:
            return "Low"
        elif occupancy_rate < 70:
            return "Medium"
        else:
            return "High"

# Initialize tracker
tracker = BusTracker()

@app.route('/')
def dashboard():
    return render_template('dashboard.html', 
                         locations=LOCATIONS, 
                         team_info=TEAM_INFO,
                         buses=BUS_ROUTES)

@app.route('/mobile')
def mobile_interface():
    return render_template('mobile.html', 
                         locations=LOCATIONS, 
                         team_info=TEAM_INFO)

# API Routes
@app.route('/api/bus_status')
def get_all_bus_status():
    status = {bus_id: tracker.get_bus_status(bus_id) for bus_id in tracker.buses}
    return jsonify(status)

@app.route('/api/bus_status/<bus_id>')
def get_single_bus_status(bus_id):
    if bus_id in tracker.buses:
        return jsonify(tracker.get_bus_status(bus_id))
    return jsonify({'error': 'Bus not found'}), 404

@app.route('/api/recommend')
def get_recommendation():
    start_point = request.args.get('start')
    end_point = request.args.get('end')
    
    if not start_point or not end_point:
        return jsonify({'error': 'Start and end points required'}), 400
    
    recommendations = tracker.get_recommendation(start_point, end_point)
    return jsonify(recommendations)

@app.route('/api/history/<bus_id>')
def get_bus_history(bus_id):
    if bus_id not in tracker.history:
        return jsonify([])
    return jsonify(tracker.history[bus_id][-20:])

@app.route('/api/locations')
def get_locations():
    return jsonify(LOCATIONS)

@app.route('/api/buses')
def get_buses():
    return jsonify(BUS_ROUTES)

@app.route('/api/start_simulation')
def start_simulation():
    if not tracker.simulation_running:
        tracker.start_simulation()
    return jsonify({'status': 'simulation started'})

@app.route('/api/team')
def get_team_info():
    return jsonify(TEAM_INFO)

if __name__ == '__main__':
    tracker.start_simulation()
    app.run(debug=True, host='0.0.0.0', port=5000)