# Packet Load Testing Tool

A web-based network load testing and security testing tool that allows you to send packets to target systems for authorized testing purposes.

## ⚠️ Legal Warning

**This tool is for AUTHORIZED security testing and load testing ONLY.**

- ✅ Use on systems you own
- ✅ Use with explicit written permission from the system owner
- ✅ Use in controlled testing environments
- ❌ NEVER use on systems without permission
- ❌ Unauthorized use is ILLEGAL

You are responsible for ensuring you have proper authorization before conducting any tests.

## Features

- 🌐 Web-based interface accessible at localhost
- 📊 Real-time progress monitoring
- 🔄 Support for HTTP/TCP and UDP protocols
- ⚙️ Configurable packet count and delay
- 📈 Live statistics (packets sent, failed, success rate)
- 🛑 Ability to stop tests mid-execution
- 🎨 Modern, responsive UI

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. Clone or download this repository:
```bash
git clone https://github.com/MacMoment/packets.git
cd packets
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the application:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Configure your test:
   - **Target IP/Hostname**: Enter the IP address or hostname to test (e.g., `localhost`, `192.168.1.100`)
   - **Target Port**: Specify the port number (default: 80 for HTTP)
   - **Protocol**: Choose between HTTP (TCP) or UDP
   - **Number of Packets**: How many packets to send (max: 10,000)
   - **Delay**: Milliseconds to wait between packets (0 for no delay)

4. Click "Start Load Test" to begin

5. Monitor real-time statistics:
   - Progress bar showing completion percentage
   - Packets sent successfully
   - Failed packets
   - Success rate

6. Click "Stop Test" to terminate the test early if needed

## Example Use Cases

### Testing Local Web Server
```
Target: localhost
Port: 8080
Protocol: HTTP
Packets: 100
Delay: 10ms
```

### Testing Network Service
```
Target: 192.168.1.50
Port: 3000
Protocol: HTTP
Packets: 500
Delay: 5ms
```

### UDP Load Test
```
Target: 192.168.1.100
Port: 5000
Protocol: UDP
Packets: 1000
Delay: 1ms
```

## Technical Details

- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **Protocols**: HTTP over TCP, UDP
- **Threading**: Multi-threaded packet sending
- **Safety Limits**: Max 10,000 packets per test

## Security Considerations

This tool is designed for:
- Load testing your own infrastructure
- Security assessments with proper authorization
- Educational purposes in controlled environments

Always ensure:
- You have written permission to test the target system
- Tests are conducted in a controlled environment
- You understand the legal implications in your jurisdiction
- You follow responsible disclosure practices

## Troubleshooting

### Port Already in Use
If you see an error about port 5000 being in use, you can change the port in `app.py`:
```python
app.run(host='127.0.0.1', port=5001, debug=False)
```

### Permission Denied
Some ports (below 1024) may require administrator/root privileges.

### Connection Refused
Ensure the target service is running and accessible from your machine.

## License

This tool is provided for educational and authorized testing purposes only. Use at your own risk and responsibility.

## Disclaimer

The authors and contributors of this tool are not responsible for any misuse or damage caused by this program. Users must comply with all applicable laws and regulations.