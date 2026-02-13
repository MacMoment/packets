#!/usr/bin/env python3
"""
Packet Load Testing Tool
========================
A web-based tool for security testing and load testing of network services.

WARNING: This tool is for AUTHORIZED security testing ONLY.
Only use this on systems you own or have explicit written permission to test.
Unauthorized use may be illegal and unethical.
"""

import socket
import threading
import time
from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

# Global variables for controlling the attack
active_tests = {}
test_lock = threading.Lock()


class PacketSender:
    """Handles sending packets to a target."""
    
    def __init__(self, target_ip, target_port, packet_count, delay_ms, test_id):
        self.target_ip = target_ip
        self.target_port = target_port
        self.packet_count = packet_count
        self.delay_ms = delay_ms / 1000.0  # Convert to seconds
        self.test_id = test_id
        self.packets_sent = 0
        self.packets_failed = 0
        self.stop_flag = False
        
    def send_http_packets(self):
        """Send HTTP packets to the target."""
        for i in range(self.packet_count):
            if self.stop_flag:
                break
                
            try:
                # Create a TCP socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                
                # Connect to target
                sock.connect((self.target_ip, self.target_port))
                
                # Send HTTP GET request
                http_request = f"GET / HTTP/1.1\r\nHost: {self.target_ip}\r\nConnection: close\r\n\r\n"
                sock.send(http_request.encode())
                
                # Receive response (optional)
                try:
                    response = sock.recv(1024)
                except socket.timeout:
                    pass
                
                sock.close()
                self.packets_sent += 1
                
            except (socket.error, ConnectionRefusedError, OSError):
                self.packets_failed += 1
            
            # Update test status
            with test_lock:
                if self.test_id in active_tests:
                    active_tests[self.test_id]['packets_sent'] = self.packets_sent
                    active_tests[self.test_id]['packets_failed'] = self.packets_failed
                    active_tests[self.test_id]['progress'] = (i + 1) / self.packet_count * 100
            
            # Delay between packets
            if self.delay_ms > 0:
                time.sleep(self.delay_ms)
        
        # Mark test as complete
        with test_lock:
            if self.test_id in active_tests:
                active_tests[self.test_id]['status'] = 'completed'
                active_tests[self.test_id]['end_time'] = datetime.now().isoformat()
    
    def send_udp_packets(self):
        """Send UDP packets to the target."""
        for i in range(self.packet_count):
            if self.stop_flag:
                break
                
            try:
                # Create a UDP socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.settimeout(1)
                
                # Send UDP packet with dummy data
                message = b"X" * 1024  # 1KB of data
                sock.sendto(message, (self.target_ip, self.target_port))
                
                sock.close()
                self.packets_sent += 1
                
            except (socket.error, OSError):
                self.packets_failed += 1
            
            # Update test status
            with test_lock:
                if self.test_id in active_tests:
                    active_tests[self.test_id]['packets_sent'] = self.packets_sent
                    active_tests[self.test_id]['packets_failed'] = self.packets_failed
                    active_tests[self.test_id]['progress'] = (i + 1) / self.packet_count * 100
            
            # Delay between packets
            if self.delay_ms > 0:
                time.sleep(self.delay_ms)
        
        # Mark test as complete
        with test_lock:
            if self.test_id in active_tests:
                active_tests[self.test_id]['status'] = 'completed'
                active_tests[self.test_id]['end_time'] = datetime.now().isoformat()
    
    def stop(self):
        """Stop the packet sending."""
        self.stop_flag = True


@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')


@app.route('/start_test', methods=['POST'])
def start_test():
    """Start a load test."""
    data = request.json
    
    # Validate input
    target_ip = data.get('target_ip')
    target_port = int(data.get('target_port', 80))
    packet_count = int(data.get('packet_count', 100))
    delay_ms = float(data.get('delay_ms', 10))
    protocol = data.get('protocol', 'http')
    
    if not target_ip:
        return jsonify({'error': 'Target IP is required'}), 400
    
    # Limit packet count for safety
    if packet_count > 10000:
        return jsonify({'error': 'Packet count limited to 10,000 for safety'}), 400
    
    # Generate test ID
    test_id = f"test_{int(time.time() * 1000)}"
    
    # Initialize test status
    with test_lock:
        active_tests[test_id] = {
            'status': 'running',
            'target_ip': target_ip,
            'target_port': target_port,
            'packet_count': packet_count,
            'packets_sent': 0,
            'packets_failed': 0,
            'progress': 0,
            'start_time': datetime.now().isoformat(),
            'protocol': protocol
        }
    
    # Create packet sender
    sender = PacketSender(target_ip, target_port, packet_count, delay_ms, test_id)
    active_tests[test_id]['sender'] = sender
    
    # Start sending packets in a background thread
    if protocol == 'http':
        thread = threading.Thread(target=sender.send_http_packets)
    else:
        thread = threading.Thread(target=sender.send_udp_packets)
    
    thread.daemon = True
    thread.start()
    
    return jsonify({'test_id': test_id, 'status': 'started'})


@app.route('/test_status/<test_id>', methods=['GET'])
def test_status(test_id):
    """Get the status of a test."""
    with test_lock:
        if test_id not in active_tests:
            return jsonify({'error': 'Test not found'}), 404
        
        # Return a copy without the sender object
        status = {k: v for k, v in active_tests[test_id].items() if k != 'sender'}
        return jsonify(status)


@app.route('/stop_test/<test_id>', methods=['POST'])
def stop_test(test_id):
    """Stop a running test."""
    with test_lock:
        if test_id not in active_tests:
            return jsonify({'error': 'Test not found'}), 404
        
        if 'sender' in active_tests[test_id]:
            active_tests[test_id]['sender'].stop()
            active_tests[test_id]['status'] = 'stopped'
        
        return jsonify({'status': 'stopped'})


@app.route('/active_tests', methods=['GET'])
def get_active_tests():
    """Get all active tests."""
    with test_lock:
        tests = {tid: {k: v for k, v in test.items() if k != 'sender'} 
                for tid, test in active_tests.items()}
        return jsonify(tests)


if __name__ == '__main__':
    print("\n" + "="*60)
    print("PACKET LOAD TESTING TOOL")
    print("="*60)
    print("\n⚠️  WARNING: FOR AUTHORIZED SECURITY TESTING ONLY!")
    print("\nThis tool is designed for:")
    print("  • Testing your own infrastructure")
    print("  • Security assessments with written permission")
    print("  • Educational purposes in controlled environments")
    print("\n❌ Unauthorized use is ILLEGAL and UNETHICAL")
    print("\nBy using this tool, you agree to use it responsibly")
    print("and only on systems you own or have permission to test.")
    print("\n" + "="*60)
    print("\n🌐 Starting web interface at http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(host='127.0.0.1', port=5000, debug=False)
