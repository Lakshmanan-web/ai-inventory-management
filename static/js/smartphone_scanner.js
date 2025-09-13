class SmartphoneScanner {
    constructor() {
        this.isConnected = false;
        this.sessionId = this.generateSessionId();
        this.qrCode = null;
        this.connectionUrl = null;
        this.checkInterval = null;
        // Initialize asynchronously without blocking
        this.init().catch(error => console.error('Scanner initialization failed:', error));
    }

    async init() {
        this.setupConnectionUrl();
        await this.createServerSession();
        this.createQRCode();
        this.startConnectionCheck();
        this.startBarcodePolling();
    }

    generateSessionId() {
        return 'scanner_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
    }

    setupConnectionUrl() {
        const protocol = 'https:';
        const host = '192.168.1.10:8000';
        this.connectionUrl = `${protocol}//${host}/scanner/mobile/${this.sessionId}`;
    }

    async createServerSession() {
        try {
            const response = await fetch(`/scanner/status/${this.sessionId}/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (response.ok) {
                console.log('Server session created successfully');
            } else {
                console.error('Failed to create server session');
            }
        } catch (error) {
            console.error('Error creating server session:', error);
        }
    }

    createQRCode() {
        // Create QR code using a simple QR code generation approach
        const qrContainer = document.getElementById('smartphone-qr-container');
        if (qrContainer) {
            // Use QR Server API as fallback for QR code generation
            const qrSize = 200;
            const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=${qrSize}x${qrSize}&data=${encodeURIComponent(this.connectionUrl)}`;
            
            qrContainer.innerHTML = `
                <div class="qr-code-wrapper">
                    <img src="${qrUrl}" alt="QR Code for Smartphone Connection" class="qr-code-image" 
                         onerror="this.style.display='none'; this.nextElementSibling.style.display='block';">
                    <div class="qr-fallback" style="display:none; padding: 20px; border: 2px dashed #ccc; text-align: center;">
                        <p><strong>Manual Connection URL:</strong></p>
                        <p style="word-break: break-all; font-family: monospace; background: #f5f5f5; padding: 10px;">${this.connectionUrl}</p>
                        <p class="text-muted small">Copy this URL and open it in your smartphone browser</p>
                    </div>
                    <p class="qr-instructions">Scan this QR code with your smartphone to connect</p>
                    <p class="connection-url small text-muted">${this.connectionUrl}</p>
                </div>
            `;
            
            // Add a small delay to ensure the image loads
            setTimeout(() => {
                const img = qrContainer.querySelector('.qr-code-image');
                if (img && img.complete && img.naturalWidth === 0) {
                    // Image failed to load, show fallback
                    img.style.display = 'none';
                    qrContainer.querySelector('.qr-fallback').style.display = 'block';
                }
            }, 2000);
        }
    }

    startConnectionCheck() {
        // Poll server every 3 seconds to check connection status
        this.connectionInterval = setInterval(async () => {
            try {
                const response = await fetch(`/scanner/status/${this.sessionId}/`);
                if (response.ok) {
                    const data = await response.json();
                    this.updateConnectionStatus(data.connected || false);
                } else {
                    this.updateConnectionStatus(false);
                }
            } catch (error) {
                this.updateConnectionStatus(false);
            }
        }, 3000);
    }

    startBarcodePolling() {
        // Poll server every 2 seconds to check for new barcodes
        this.barcodeInterval = setInterval(async () => {
            try {
                const response = await fetch(`/scanner/status/${this.sessionId}/`);
                if (response.ok) {
                    const data = await response.json();
                    if (data.scanned_barcodes && data.scanned_barcodes.length > 0) {
                        // Get the most recent barcode
                        const latestBarcode = data.scanned_barcodes[data.scanned_barcodes.length - 1];
                        this.handleReceivedBarcode(latestBarcode.barcode);
                    }
                }
            } catch (error) {
                console.error('Error polling for barcodes:', error);
            }
        }, 2000);
    }

    handleReceivedBarcode(barcode) {
        // Find barcode input field and populate it
        const barcodeInput = document.querySelector('input[name="barcode"], #id_barcode, input[placeholder*="barcode" i]');
        if (barcodeInput && barcodeInput.value !== barcode) {
            barcodeInput.value = barcode;
            barcodeInput.focus();
            
            // Trigger change event
            const event = new Event('change', { bubbles: true });
            barcodeInput.dispatchEvent(event);
            
            this.showNotification(`Barcode received: ${barcode}`, 'success');
            
            // Auto-submit if there's a submit button nearby
            const form = barcodeInput.closest('form');
            if (form) {
                const submitBtn = form.querySelector('button[type="submit"], input[type="submit"]');
                if (submitBtn && !submitBtn.disabled) {
                    // Small delay to allow user to see the populated field
                    setTimeout(() => {
                        if (confirm('Barcode scanned! Submit the form?')) {
                            submitBtn.click();
                        }
                    }, 1000);
                }
            }
        }
    }



    onDeviceConnected(data) {
        this.isConnected = true;
        this.updateConnectionStatus('Connected', 'success');
        this.showNotification('Smartphone connected successfully!', 'success');
        
        // Update UI to show connected state
        const statusElement = document.getElementById('smartphone-connection-status');
        if (statusElement) {
            statusElement.innerHTML = `
                <span class="status-indicator connected"></span>
                <span class="status-text">Connected: ${data.deviceInfo || 'Smartphone'}</span>
            `;
        }
    }

    onDeviceDisconnected() {
        this.isConnected = false;
        this.updateConnectionStatus('Disconnected', 'warning');
        this.showNotification('Smartphone disconnected', 'warning');
        
        const statusElement = document.getElementById('smartphone-connection-status');
        if (statusElement) {
            statusElement.innerHTML = `
                <span class="status-indicator disconnected"></span>
                <span class="status-text">Waiting for connection...</span>
            `;
        }
    }

    onBarcodeReceived(barcode) {
        // Fill the barcode input field
        const barcodeInput = document.getElementById('id_barcode');
        if (barcodeInput) {
            barcodeInput.value = barcode;
            barcodeInput.dispatchEvent(new Event('input', { bubbles: true }));
            barcodeInput.dispatchEvent(new Event('change', { bubbles: true }));
        }

        this.showNotification(`Barcode scanned: ${barcode}`, 'success');
        
        // Trigger form validation or other events
        if (window.barcodeScanner && window.barcodeScanner.validateBarcode) {
            window.barcodeScanner.validateBarcode(barcode);
        }
    }

    updateConnectionStatus(status, type) {
        const statusElement = document.getElementById('smartphone-status-text');
        if (statusElement) {
            statusElement.textContent = status;
            statusElement.className = `status-text ${type}`;
        }
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `smartphone-notification ${type}`;
        notification.innerHTML = `
            <span class="notification-icon">📱</span>
            <span class="notification-message">${message}</span>
        `;

        // Add to page
        document.body.appendChild(notification);

        // Auto remove after 3 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 3000);
    }

    toggleConnection() {
        const container = document.getElementById('smartphone-scanner-container');
        if (container) {
            container.style.display = container.style.display === 'none' ? 'block' : 'none';
        }
    }

    disconnect() {
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
        }
        
        // Notify server about disconnection
        fetch(`/api/scanner/disconnect/${this.sessionId}`, {
            method: 'POST'
        }).catch(error => console.log('Disconnect notification failed:', error));
        
        this.isConnected = false;
        this.updateConnectionStatus('Disconnected', 'info');
    }

    destroy() {
        this.disconnect();
        const container = document.getElementById('smartphone-scanner-container');
        if (container) {
            container.remove();
        }
    }
}

// Initialize smartphone scanner when DOM is loaded
if (typeof window !== 'undefined') {
    window.SmartphoneScanner = SmartphoneScanner;
    
    // WebSocket functionality
    let socket = null;
    let roomName = 'scanner_' + Math.random().toString(36).substr(2, 9);
    
    function initializeWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/scanner/${roomName}/`;
        
        socket = new WebSocket(wsUrl);
        
        socket.onopen = function(e) {
            console.log('WebSocket connection established');
            updateConnectionStatus('Connected', 'success');
        };
        
        socket.onmessage = function(e) {
            const data = JSON.parse(e.data);
            handleWebSocketMessage(data);
        };
        
        socket.onclose = function(e) {
            console.log('WebSocket connection closed');
            updateConnectionStatus('Disconnected', 'danger');
            // Attempt to reconnect after 3 seconds
            setTimeout(initializeWebSocket, 3000);
        };
        
        socket.onerror = function(e) {
            console.error('WebSocket error:', e);
            updateConnectionStatus('Error', 'warning');
        };
    }
    
    function handleWebSocketMessage(data) {
        switch(data.type) {
            case 'barcode_result':
                displayProductInfo(data.product, data.barcode);
                break;
            case 'status_update':
                console.log('Scanner status:', data.status);
                break;
            case 'error':
                console.error('WebSocket error:', data.message);
                break;
        }
    }
    
    function sendBarcodeToServer(barcode) {
        if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify({
                type: 'barcode_scan',
                barcode: barcode,
                user_id: getCurrentUserId(),
                timestamp: new Date().toISOString()
            }));
        } else {
            // Fallback to HTTP request if WebSocket is not available
            sendBarcodeViaHTTP(barcode);
        }
    }
    
    function sendBarcodeViaHTTP(barcode) {
        fetch('/scanner/api/scan/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                barcode: barcode,
                timestamp: new Date().toISOString()
            })
        })
        .then(response => response.json())
        .then(data => {
            displayProductInfo(data.product, barcode);
        })
        .catch(error => {
            console.error('Error sending barcode:', error);
        });
    }
    
    function displayProductInfo(product, barcode) {
        const resultDiv = document.getElementById('scan-result');
        if (product && product.found) {
            resultDiv.innerHTML = `
                <div class="alert alert-success">
                    <h5>Product Found!</h5>
                    <p><strong>Name:</strong> ${product.name}</p>
                    <p><strong>SKU:</strong> ${product.sku}</p>
                    <p><strong>Price:</strong> $${product.unit_price}</p>
                    <p><strong>Category:</strong> ${product.category || 'N/A'}</p>
                    <p><strong>Barcode:</strong> ${barcode}</p>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="alert alert-warning">
                    <h5>Product Not Found</h5>
                    <p>Barcode: ${barcode}</p>
                    <p>${product?.message || 'No product found with this barcode'}</p>
                </div>
            `;
        }
    }
    
    function getCurrentUserId() {
        // Try to get user ID from a meta tag or global variable
        const userMeta = document.querySelector('meta[name="user-id"]');
        return userMeta ? userMeta.content : 'anonymous';
    }
    
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    // Initialize WebSocket when DOM is loaded
    document.addEventListener('DOMContentLoaded', function() {
        initializeWebSocket();
    });
}