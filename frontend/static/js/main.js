// Law Firm Chatbot - Shared JavaScript Utilities

// Configuration
const CONFIG = {
    API_BASE_URL: '/api/v1',
    API_KEY: 'your_api_key_here', // This should be configured per environment
    VOICE_SETTINGS: {
        recognition: {
            language: 'en-US',
            continuous: false,
            interimResults: true
        },
        synthesis: {
            voice: 'professional_female',
            speed: 1.0,
            language: 'en-US'
        }
    },
    FILE_UPLOAD: {
        maxSize: 50 * 1024 * 1024, // 50MB
        allowedTypes: ['.pdf', '.docx', '.doc', '.txt']
    }
};

// Utility Functions
class Utils {
    // API Helper
    static async apiRequest(endpoint, options = {}) {
        const url = `${CONFIG.API_BASE_URL}${endpoint}`;
        const defaultOptions = {
            headers: {
                'X-API-Key': CONFIG.API_KEY,
                ...(options.body && !(options.body instanceof FormData) && {
                    'Content-Type': 'application/json'
                })
            }
        };

        const config = {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers
            }
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const error = await response.json().catch(() => ({ 
                    error: 'Request failed', 
                    details: { message: `HTTP ${response.status}` }
                }));
                throw new Error(error.error || `HTTP ${response.status}`);
            }

            // Handle different response types
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            } else if (contentType && contentType.includes('audio/')) {
                return await response.blob();
            } else {
                return await response.text();
            }
        } catch (error) {
            console.error('API Request failed:', error);
            throw error;
        }
    }

    // Format file size
    static formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // Format date
    static formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    // Show notification
    static showNotification(message, type = 'info', duration = 5000) {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} notification`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1000;
            min-width: 300px;
            animation: slideInRight 0.3s ease-out;
        `;
        notification.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span>${message}</span>
                <button onclick="this.parentElement.parentElement.remove()" style="background: none; border: none; font-size: 1.5rem; cursor: pointer;">&times;</button>
            </div>
        `;

        document.body.appendChild(notification);

        // Auto remove after duration
        setTimeout(() => {
            if (notification.parentNode) {
                notification.style.animation = 'slideOutRight 0.3s ease-in';
                setTimeout(() => notification.remove(), 300);
            }
        }, duration);
    }

    // Validate file
    static validateFile(file) {
        const errors = [];

        // Check file size
        if (file.size > CONFIG.FILE_UPLOAD.maxSize) {
            errors.push(`File size exceeds ${this.formatFileSize(CONFIG.FILE_UPLOAD.maxSize)} limit`);
        }

        // Check file type
        const extension = '.' + file.name.split('.').pop().toLowerCase();
        if (!CONFIG.FILE_UPLOAD.allowedTypes.includes(extension)) {
            errors.push(`File type ${extension} is not supported. Allowed types: ${CONFIG.FILE_UPLOAD.allowedTypes.join(', ')}`);
        }

        return {
            valid: errors.length === 0,
            errors
        };
    }

    // Loading state management
    static setLoading(element, loading = true) {
        if (loading) {
            element.disabled = true;
            element.dataset.originalText = element.textContent;
            element.innerHTML = '<span class="spinner"></span> Loading...';
        } else {
            element.disabled = false;
            element.textContent = element.dataset.originalText || 'Submit';
        }
    }

    // Debounce function
    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    // Generate unique ID
    static generateId() {
        return 'id_' + Math.random().toString(36).substr(2, 9);
    }

    // Escape HTML
    static escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Copy to clipboard
    static async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.showNotification('Copied to clipboard', 'success', 2000);
        } catch (err) {
            console.error('Failed to copy:', err);
            this.showNotification('Failed to copy to clipboard', 'error');
        }
    }
}

// Voice Interface
class VoiceInterface {
    constructor() {
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.isRecording = false;
        this.isSupported = this.checkSupport();
    }

    checkSupport() {
        return 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window;
    }

    initializeRecognition() {
        if (!this.isSupported) {
            throw new Error('Speech recognition not supported in this browser');
        }

        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.recognition = new SpeechRecognition();
        
        Object.assign(this.recognition, CONFIG.VOICE_SETTINGS.recognition);

        return this.recognition;
    }

    async startRecording() {
        if (!this.recognition) {
            this.initializeRecognition();
        }

        return new Promise((resolve, reject) => {
            this.recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                resolve(transcript);
            };

            this.recognition.onerror = (event) => {
                reject(new Error(event.error));
            };

            this.recognition.onend = () => {
                this.isRecording = false;
            };

            this.isRecording = true;
            this.recognition.start();
        });
    }

    stopRecording() {
        if (this.recognition && this.isRecording) {
            this.recognition.stop();
        }
    }

    async speak(text, voice = CONFIG.VOICE_SETTINGS.synthesis.voice, speed = CONFIG.VOICE_SETTINGS.synthesis.speed) {
        return new Promise((resolve, reject) => {
            if (!this.synthesis) {
                reject(new Error('Speech synthesis not supported'));
                return;
            }

            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = speed;
            utterance.lang = CONFIG.VOICE_SETTINGS.synthesis.language;

            // Try to set specific voice if available
            const voices = this.synthesis.getVoices();
            const selectedVoice = voices.find(v => 
                v.name.toLowerCase().includes(voice.toLowerCase()) ||
                (voice.includes('female') && v.name.toLowerCase().includes('female')) ||
                (voice.includes('male') && v.name.toLowerCase().includes('male'))
            );
            
            if (selectedVoice) {
                utterance.voice = selectedVoice;
            }

            utterance.onend = () => resolve();
            utterance.onerror = (event) => reject(new Error(event.error));

            this.synthesis.speak(utterance);
        });
    }

    async processVoiceToText(audioBlob) {
        const formData = new FormData();
        formData.append('audio_file', audioBlob, 'recording.wav');

        return await Utils.apiRequest('/voice/upload-and-process', {
            method: 'POST',
            body: formData
        });
    }

    async textToSpeech(text, voice = 'professional_female', speed = 1.0) {
        const response = await Utils.apiRequest('/voice/tts', {
            method: 'POST',
            body: JSON.stringify({
                text,
                voice,
                speed
            })
        });

        return response; // This will be a blob for audio
    }
}

// File Upload Handler
class FileUploadHandler {
    constructor(dropZone, fileInput, onFileSelect, onUploadProgress) {
        this.dropZone = dropZone;
        this.fileInput = fileInput;
        this.onFileSelect = onFileSelect;
        this.onUploadProgress = onUploadProgress;
        
        this.init();
    }

    init() {
        // File input change
        this.fileInput.addEventListener('change', (e) => {
            this.handleFiles(e.target.files);
        });

        // Drag and drop
        this.dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.dropZone.classList.add('dragover');
        });

        this.dropZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            this.dropZone.classList.remove('dragover');
        });

        this.dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            this.dropZone.classList.remove('dragover');
            this.handleFiles(e.dataTransfer.files);
        });
    }

    handleFiles(files) {
        Array.from(files).forEach(file => {
            const validation = Utils.validateFile(file);
            if (validation.valid) {
                this.onFileSelect(file);
            } else {
                validation.errors.forEach(error => {
                    Utils.showNotification(error, 'error');
                });
            }
        });
    }

    async uploadFile(file, endpoint = '/documents/upload') {
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await Utils.apiRequest(endpoint, {
                method: 'POST',
                body: formData
            });

            if (this.onUploadProgress) {
                this.onUploadProgress(100, file);
            }

            return response;
        } catch (error) {
            if (this.onUploadProgress) {
                this.onUploadProgress(0, file, error);
            }
            throw error;
        }
    }
}

// WebSocket Chat Handler
class ChatWebSocket {
    constructor(url, onMessage, onError, onClose) {
        this.url = url;
        this.ws = null;
        this.onMessage = onMessage;
        this.onError = onError;
        this.onClose = onClose;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
    }

    connect() {
        try {
            this.ws = new WebSocket(this.url);
            
            this.ws.onopen = () => {
                console.log('WebSocket connected');
                this.reconnectAttempts = 0;
            };

            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this.onMessage(data);
                } catch (e) {
                    console.error('Failed to parse WebSocket message:', e);
                }
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                if (this.onError) this.onError(error);
            };

            this.ws.onclose = () => {
                console.log('WebSocket closed');
                if (this.onClose) this.onClose();
                this.attemptReconnect();
            };
        } catch (error) {
            console.error('Failed to create WebSocket:', error);
            if (this.onError) this.onError(error);
        }
    }

    attemptReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            setTimeout(() => {
                console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
                this.connect();
            }, 2000 * this.reconnectAttempts);
        }
    }

    send(data) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        } else {
            console.error('WebSocket is not connected');
        }
    }

    close() {
        if (this.ws) {
            this.ws.close();
        }
    }
}

// Initialize tooltips and other UI enhancements when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Add CSS animations
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideInRight {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        @keyframes slideOutRight {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
        
        .notification {
            animation: slideInRight 0.3s ease-out;
        }
    `;
    document.head.appendChild(style);

    // Initialize any global UI components
    initializeGlobalComponents();
});

// Global component initialization
function initializeGlobalComponents() {
    // Auto-hide alerts after 5 seconds
    document.querySelectorAll('.alert').forEach(alert => {
        if (!alert.classList.contains('persistent')) {
            setTimeout(() => {
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 300);
            }, 5000);
        }
    });

    // Add copy functionality to code blocks
    document.querySelectorAll('pre code').forEach(codeBlock => {
        const copyButton = document.createElement('button');
        copyButton.textContent = 'Copy';
        copyButton.className = 'btn btn-sm btn-secondary';
        copyButton.style.cssText = 'position: absolute; top: 8px; right: 8px; font-size: 0.75rem;';
        
        copyButton.onclick = () => {
            Utils.copyToClipboard(codeBlock.textContent);
        };
        
        const container = codeBlock.parentElement;
        container.style.position = 'relative';
        container.appendChild(copyButton);
    });
}

// Export for use in other modules
window.LawFirmChatbot = {
    Utils,
    VoiceInterface,
    FileUploadHandler,
    ChatWebSocket,
    CONFIG
};
