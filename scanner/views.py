import json
import logging
import uuid
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.shortcuts import render, redirect

logger = logging.getLogger(__name__)

# In-memory storage for scanner sessions
scanner_sessions = {}

class ScannerSession:
    def __init__(self, session_id):
        self.session_id = session_id
        self.created_at = timezone.now()
        self.last_heartbeat = timezone.now()
        self.connected = False
        self.device_info = None
        self.scanned_barcodes = []
        
    def update_heartbeat(self):
        self.last_heartbeat = timezone.now()
        
    def add_barcode(self, barcode):
        self.scanned_barcodes.append({
            'barcode': barcode,
            'timestamp': timezone.now().isoformat()
        })
        
    def to_dict(self):
        return {
            'session_id': self.session_id,
            'created_at': self.created_at.isoformat(),
            'last_heartbeat': self.last_heartbeat.isoformat(),
            'connected': self.connected,
            'device_info': self.device_info,
            'scanned_barcodes': self.scanned_barcodes
        }

class ScannerSession:
    def __init__(self, session_id):
        self.session_id = session_id
        self.connected = False
        self.device_info = None
        self.last_heartbeat = timezone.now()
        self.pending_barcodes = []
        self.connection_time = timezone.now()
    
    def update_heartbeat(self):
        self.last_heartbeat = timezone.now()
    
    def is_active(self):
        # Consider session active if heartbeat within last 30 seconds
        return (timezone.now() - self.last_heartbeat).seconds < 30
    
    def add_barcode(self, barcode):
        self.pending_barcodes.append({
            'barcode': barcode,
            'timestamp': timezone.now().isoformat()
        })
        # Keep only last 10 barcodes
        if len(self.pending_barcodes) > 10:
            self.pending_barcodes.pop(0)
    
    def get_latest_barcode(self):
        if self.pending_barcodes:
            return self.pending_barcodes[-1]
        return None
    
    def clear_barcodes(self):
        self.pending_barcodes.clear()

@csrf_exempt
@require_http_methods(["POST"])
def connect_mobile_scanner(request, session_id):
    """Handle mobile scanner connection"""
    try:
        data = json.loads(request.body)
        
        if session_id not in scanner_sessions:
            scanner_sessions[session_id] = ScannerSession(session_id)
        
        session = scanner_sessions[session_id]
        session.connected = True
        session.device_info = data.get('deviceInfo', '')
        session.update_heartbeat()
        
        logger.info(f"Mobile scanner connected: {session_id}")
        return JsonResponse({'status': 'connected', 'session_id': session_id})
        
    except Exception as e:
        logger.error(f"Error connecting mobile scanner: {e}")
        return JsonResponse({'error': 'Connection failed'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def mobile_scanner_heartbeat(request, session_id):
    """Handle mobile scanner heartbeat"""
    if session_id in scanner_sessions:
        scanner_sessions[session_id].update_heartbeat()
        return JsonResponse({'status': 'heartbeat received'})
    
    return JsonResponse({'error': 'Session not found'}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def receive_barcode(request, session_id):
    """Handle barcode data from mobile scanner"""
    try:
        data = json.loads(request.body)
        barcode = data.get('barcode', '')
        
        if not barcode:
            return JsonResponse({'error': 'No barcode provided'}, status=400)
        
        if session_id not in scanner_sessions:
            return JsonResponse({'error': 'Session not found'}, status=404)
        
        session = scanner_sessions[session_id]
        session.add_barcode(barcode)
        session.update_heartbeat()
        
        logger.info(f"Barcode received from {session_id}: {barcode}")
        return JsonResponse({
            'status': 'barcode received',
            'barcode': barcode,
            'session_id': session_id
        })
        
    except Exception as e:
        logger.error(f"Error receiving barcode: {e}")
        return JsonResponse({'error': 'Failed to process barcode'}, status=500)


def mobile_scanner(request, session_id):
    """Serve the mobile scanner interface"""
    # Create or get session
    if session_id not in scanner_sessions:
        scanner_sessions[session_id] = ScannerSession(session_id)
    
    context = {
        'session_id': session_id,
        'timestamp': timezone.now().isoformat()
    }
    
    return render(request, 'scanner/mobile_scanner.html', context)

@csrf_exempt
@require_http_methods(["POST"])
def connect_scanner(request, session_id):
    """Handle smartphone connection"""
    try:
        data = json.loads(request.body)
        
        # Create or update session
        if session_id not in scanner_sessions:
            scanner_sessions[session_id] = ScannerSession(session_id)
        
        session = scanner_sessions[session_id]
        session.connected = True
        session.device_info = data.get('deviceInfo', 'Unknown Device')
        session.update_heartbeat()
        
        logger.info(f"Scanner connected: {session_id} - {session.device_info}")
        
        return JsonResponse({
            'status': 'connected',
            'session_id': session_id,
            'message': 'Scanner connected successfully'
        })
        
    except Exception as e:
        logger.error(f"Connection error for {session_id}: {str(e)}")
        return JsonResponse({
            'status': 'error',
            'message': 'Connection failed'
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def disconnect_scanner(request, session_id):
    """Handle smartphone disconnection"""
    if session_id in scanner_sessions:
        session = scanner_sessions[session_id]
        session.connected = False
        logger.info(f"Scanner disconnected: {session_id}")
        
        return JsonResponse({
            'status': 'disconnected',
            'message': 'Scanner disconnected successfully'
        })
    
    return JsonResponse({
        'status': 'error',
        'message': 'Session not found'
    }, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def heartbeat(request, session_id):
    """Handle heartbeat from smartphone"""
    if session_id in scanner_sessions:
        session = scanner_sessions[session_id]
        session.update_heartbeat()
        
        return JsonResponse({
            'status': 'ok',
            'timestamp': timezone.now().isoformat()
        })
    
    return JsonResponse({
        'status': 'error',
        'message': 'Session not found'
    }, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def receive_barcode(request, session_id):
    """Receive barcode from smartphone"""
    try:
        data = json.loads(request.body)
        barcode = data.get('barcode')
        
        if not barcode:
            return JsonResponse({
                'status': 'error',
                'message': 'Barcode is required'
            }, status=400)
        
        if session_id in scanner_sessions:
            session = scanner_sessions[session_id]
            session.add_barcode(barcode)
            session.update_heartbeat()
            
            logger.info(f"Barcode received from {session_id}: {barcode}")
            
            return JsonResponse({
                'status': 'received',
                'barcode': barcode,
                'message': 'Barcode received successfully'
            })
        
        return JsonResponse({
            'status': 'error',
            'message': 'Session not found'
        }, status=404)
        
    except Exception as e:
        logger.error(f"Barcode receive error for {session_id}: {str(e)}")
        return JsonResponse({
            'status': 'error',
            'message': 'Failed to process barcode'
        }, status=400)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def scanner_status(request, session_id):
    """Handle scanner status requests"""
    if request.method == 'GET':
        # Return current session status
        if session_id in scanner_sessions:
            session = scanner_sessions[session_id]
            
            # Clean up inactive sessions
            if not session.is_active():
                session.connected = False
            
            latest_barcode = session.get_latest_barcode()
            
            response_data = {
                'status': 'active',
                'session_id': session_id,
                'connected': session.connected and session.is_active(),
                'last_heartbeat': session.last_heartbeat.isoformat(),
                'device_info': session.device_info,
                'pending_barcodes': session.pending_barcodes
            }
            
            if latest_barcode:
                response_data['barcode'] = latest_barcode['barcode']
                response_data['barcode_timestamp'] = latest_barcode['timestamp']
                # Clear the barcode after sending it
                session.clear_barcodes()
            
            return JsonResponse(response_data)
        return JsonResponse({'status': 'not_found', 'session_id': session_id})
    
    elif request.method == 'POST':
        # Create or update session
        if session_id not in scanner_sessions:
            scanner_sessions[session_id] = ScannerSession(session_id)
        
        logger.info(f"Session created: {session_id}")
        return JsonResponse({'status': 'Session initialized', 'session_id': session_id})
    
    return JsonResponse({'error': 'Session not found'}, status=404)

@require_http_methods(["GET"])
def list_active_sessions(request):
    """List all active scanner sessions (for debugging)"""
    active_sessions = []
    
    for session_id, session in scanner_sessions.items():
        if session.is_active():
            active_sessions.append({
                'session_id': session_id,
                'connected': session.connected,
                'device_info': session.device_info,
                'connection_time': session.connection_time.isoformat(),
                'last_heartbeat': session.last_heartbeat.isoformat(),
                'pending_barcodes_count': len(session.pending_barcodes)
            })
    
    return JsonResponse({
        'active_sessions': active_sessions,
        'total_count': len(active_sessions)
    })

# Cleanup function to remove old sessions
def cleanup_old_sessions():
    """Remove sessions older than 1 hour"""
    current_time = timezone.now()
    sessions_to_remove = []
    
    for session_id, session in scanner_sessions.items():
        if (current_time - session.last_heartbeat).total_seconds() > 3600:  # 1 hour
            sessions_to_remove.append(session_id)
    
    for session_id in sessions_to_remove:
        del scanner_sessions[session_id]
    
    return len(sessions_to_remove)

def scanner_home(request):
    """Scanner home page with options to start scanning"""
    return render(request, 'scanner/scanner_home.html')

def create_mobile_session(request):
    """Create a new mobile scanner session and redirect to it"""
    session_id = str(uuid.uuid4())
    scanner_sessions[session_id] = ScannerSession(session_id)
    return redirect('scanner:mobile_scanner', session_id=session_id)