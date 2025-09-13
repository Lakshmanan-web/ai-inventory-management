/**
 * Barcode Scanner Module
 * Provides barcode scanning functionality using device camera and QuaggaJS
 */

class BarcodeScanner {
    constructor() {
        this.isScanning = false;
        this.stream = null;
        this.onBarcodeDetected = null;
        this.externalScannerBuffer = '';
        this.externalScannerTimeout = null;
        this.isExternalScannerEnabled = true;
    }

    /**
     * Initialize the barcode scanner
     * @param {Function} callback - Callback function when barcode is detected
     */
    init(callback) {
        this.onBarcodeDetected = callback;
        this.createScannerModal();
        this.bindEvents();
        this.initExternalScanner();
    }

    /**
     * Create the scanner modal HTML
     */
    createScannerModal() {
        const modalHTML = `
            <div class="modal fade" id="barcodeScannerModal" tabindex="-1" aria-labelledby="barcodeScannerModalLabel" aria-hidden="true">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title" id="barcodeScannerModalLabel">
                                <i class="fas fa-camera me-2"></i>
                                Scan Barcode
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body">
                            <div class="scanner-container">
                                <div id="scanner-preview" class="scanner-preview">
                                    <div class="scanner-overlay">
                                        <div class="scanner-line"></div>
                                        <div class="scanner-corners">
                                            <div class="corner top-left"></div>
                                            <div class="corner top-right"></div>
                                            <div class="corner bottom-left"></div>
                                            <div class="corner bottom-right"></div>
                                        </div>
                                    </div>
                                </div>
                                <div id="scanner-status" class="scanner-status mt-3">
                                    <div class="alert alert-info">
                                        <i class="fas fa-info-circle me-2"></i>
                                        Position the barcode within the scanning area
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                <i class="fas fa-times me-2"></i>
                                Cancel
                            </button>
                            <button type="button" id="toggle-flashlight" class="btn btn-outline-primary" style="display: none;">
                                <i class="fas fa-flashlight me-2"></i>
                                Toggle Flash
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if present
        const existingModal = document.getElementById('barcodeScannerModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // Add modal to body
        document.body.insertAdjacentHTML('beforeend', modalHTML);
    }

    /**
     * Bind event listeners
     */
    bindEvents() {
        const modal = document.getElementById('barcodeScannerModal');
        const toggleFlashBtn = document.getElementById('toggle-flashlight');
        
        // Modal events
        modal.addEventListener('shown.bs.modal', () => this.startScanning());
        modal.addEventListener('hidden.bs.modal', () => this.stopScanning());
        
        // Flashlight toggle
        if (toggleFlashBtn) {
            toggleFlashBtn.addEventListener('click', () => this.toggleFlashlight());
        }
    }

    /**
     * Start barcode scanning
     */
    async startScanning() {
        if (this.isScanning) return;
        
        try {
            this.updateStatus('Initializing camera...', 'info');
            
            // Check if QuaggaJS is loaded
            if (typeof Quagga === 'undefined') {
                throw new Error('QuaggaJS library not loaded');
            }
            
            // Initialize Quagga
            await new Promise((resolve, reject) => {
                Quagga.init({
                    inputStream: {
                        name: "Live",
                        type: "LiveStream",
                        target: document.querySelector('#scanner-preview'),
                        constraints: {
                            width: 640,
                            height: 480,
                            facingMode: "environment" // Use back camera
                        }
                    },
                    locator: {
                        patchSize: "medium",
                        halfSample: true
                    },
                    numOfWorkers: 2,
                    decoder: {
                        readers: [
                            "code_128_reader",
                            "ean_reader",
                            "ean_8_reader",
                            "code_39_reader",
                            "code_39_vin_reader",
                            "codabar_reader",
                            "upc_reader",
                            "upc_e_reader",
                            "i2of5_reader"
                        ]
                    },
                    locate: true
                }, (err) => {
                    if (err) {
                        reject(err);
                        return;
                    }
                    resolve();
                });
            });
            
            // Start scanning
            Quagga.start();
            this.isScanning = true;
            
            // Listen for barcode detection
            Quagga.onDetected((result) => {
                const code = result.codeResult.code;
                this.handleBarcodeDetected(code);
            });
            
            this.updateStatus('Scanning... Position barcode in the frame', 'success');
            
            // Show flashlight button if supported
            this.checkFlashlightSupport();
            
        } catch (error) {
            console.error('Error starting barcode scanner:', error);
            this.updateStatus(`Error: ${error.message}`, 'danger');
        }
    }

    /**
     * Stop barcode scanning
     */
    stopScanning() {
        if (!this.isScanning) return;
        
        try {
            if (typeof Quagga !== 'undefined') {
                Quagga.stop();
                Quagga.offDetected();
            }
            
            this.isScanning = false;
            this.updateStatus('Scanner stopped', 'info');
            
        } catch (error) {
            console.error('Error stopping scanner:', error);
        }
    }

    /**
     * Handle barcode detection
     * @param {string} barcode - Detected barcode
     */
    handleBarcodeDetected(barcode) {
        if (!barcode) return;
        
        // Vibrate if supported
        if (navigator.vibrate) {
            navigator.vibrate(200);
        }
        
        // Play success sound
        this.playSuccessSound();
        
        // Update status
        this.updateStatus(`Barcode detected: ${barcode}`, 'success');
        
        // Call callback function
        if (this.onBarcodeDetected) {
            this.onBarcodeDetected(barcode);
        }
        
        // Close modal after short delay
        setTimeout(() => {
            const modal = bootstrap.Modal.getInstance(document.getElementById('barcodeScannerModal'));
            if (modal) {
                modal.hide();
            }
        }, 1000);
    }

    /**
     * Update scanner status message
     * @param {string} message - Status message
     * @param {string} type - Alert type (info, success, warning, danger)
     */
    updateStatus(message, type = 'info') {
        const statusElement = document.getElementById('scanner-status');
        if (statusElement) {
            statusElement.innerHTML = `
                <div class="alert alert-${type}">
                    <i class="fas fa-${this.getIconForType(type)} me-2"></i>
                    ${message}
                </div>
            `;
        }
    }

    /**
     * Get icon for alert type
     * @param {string} type - Alert type
     * @returns {string} Icon class
     */
    getIconForType(type) {
        const icons = {
            info: 'info-circle',
            success: 'check-circle',
            warning: 'exclamation-triangle',
            danger: 'exclamation-circle'
        };
        return icons[type] || 'info-circle';
    }

    /**
     * Check flashlight support
     */
    async checkFlashlightSupport() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ video: true });
            const track = stream.getVideoTracks()[0];
            const capabilities = track.getCapabilities();
            
            if (capabilities.torch) {
                document.getElementById('toggle-flashlight').style.display = 'inline-block';
            }
            
            // Stop the test stream
            track.stop();
        } catch (error) {
            console.log('Flashlight not supported:', error);
        }
    }

    /**
     * Toggle flashlight
     */
    async toggleFlashlight() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ video: true });
            const track = stream.getVideoTracks()[0];
            const capabilities = track.getCapabilities();
            
            if (capabilities.torch) {
                const settings = track.getSettings();
                await track.applyConstraints({
                    advanced: [{ torch: !settings.torch }]
                });
            }
        } catch (error) {
            console.error('Error toggling flashlight:', error);
        }
    }

    /**
     * Play success sound
     */
    playSuccessSound() {
        try {
            const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIG2m98OScTgwOUarm7blmGgU7k9n1unEiBC13yO/eizEIHWq+8+OWT');
            audio.play().catch(() => {});
        } catch (error) {
            // Ignore audio errors
        }
    }

    /**
     * Open scanner modal
     */
    openScanner() {
        const modal = new bootstrap.Modal(document.getElementById('barcodeScannerModal'));
        modal.show();
    }

    /**
     * Initialize external barcode scanner support
     */
    initExternalScanner() {
        // Listen for keyboard input from external scanners
        document.addEventListener('keydown', (event) => {
            if (!this.isExternalScannerEnabled) return;
            
            // Ignore if user is typing in an input field (except barcode field)
            const activeElement = document.activeElement;
            const isInputField = activeElement && 
                (activeElement.tagName === 'INPUT' || activeElement.tagName === 'TEXTAREA') &&
                activeElement.id !== 'id_barcode';
            
            if (isInputField) return;
            
            // Handle Enter key (end of barcode scan)
            if (event.key === 'Enter' && this.externalScannerBuffer.length > 0) {
                event.preventDefault();
                this.handleExternalScannerInput(this.externalScannerBuffer.trim());
                this.externalScannerBuffer = '';
                return;
            }
            
            // Handle regular characters
            if (event.key.length === 1) {
                event.preventDefault();
                this.externalScannerBuffer += event.key;
                
                // Clear buffer after timeout (in case Enter is missed)
                clearTimeout(this.externalScannerTimeout);
                this.externalScannerTimeout = setTimeout(() => {
                    if (this.externalScannerBuffer.length > 0) {
                        this.handleExternalScannerInput(this.externalScannerBuffer.trim());
                        this.externalScannerBuffer = '';
                    }
                }, 100); // 100ms timeout
            }
        });
    }

    /**
     * Handle input from external barcode scanner
     * @param {string} barcode - Scanned barcode from external device
     */
    handleExternalScannerInput(barcode) {
        // Validate barcode (minimum length and contains only valid characters)
        if (barcode.length < 3) return;
        
        // Check if barcode contains only alphanumeric characters and common barcode symbols
        const validBarcodePattern = /^[A-Za-z0-9\-_\.\s]+$/;
        if (!validBarcodePattern.test(barcode)) return;
        
        // Show notification that external scanner was detected
        this.showExternalScannerNotification(barcode);
        
        // Handle the barcode detection
        this.handleBarcodeDetected(barcode);
    }

    /**
     * Show notification for external scanner detection
     * @param {string} barcode - Detected barcode
     */
    showExternalScannerNotification(barcode) {
        // Create temporary notification
        const notification = document.createElement('div');
        notification.className = 'alert alert-success position-fixed external-scanner-notification';
        notification.style.cssText = `
            top: 20px;
            right: 20px;
            z-index: 9999;
            min-width: 300px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        `;
        notification.innerHTML = `
            <i class="fas fa-barcode me-2"></i>
            <strong>External Scanner Detected:</strong><br>
            <code>${barcode}</code>
        `;
        
        document.body.appendChild(notification);
        
        // Remove notification after 3 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 3000);
    }

    /**
     * Enable or disable external scanner
     * @param {boolean} enabled - Whether to enable external scanner
     */
    setExternalScannerEnabled(enabled) {
        this.isExternalScannerEnabled = enabled;
    }
}

// Initialize barcode scanner when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Create global scanner instance
    window.barcodeScanner = new BarcodeScanner();
    
    // Initialize scanner for product form
    if (document.getElementById('id_barcode')) {
        window.barcodeScanner.init(function(barcode) {
            // Fill the barcode field
            const barcodeField = document.getElementById('id_barcode');
            if (barcodeField) {
                barcodeField.value = barcode;
                barcodeField.dispatchEvent(new Event('input', { bubbles: true }));
            }
        });
    }
});