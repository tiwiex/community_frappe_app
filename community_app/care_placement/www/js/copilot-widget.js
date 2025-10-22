/**
 * Copilot Studio Integration for Care Placement Site
 * This script provides a reusable chat widget that can be added to any page
 */

class CopilotWidget {
    constructor(options = {}) {
        this.options = {
            directLineSecret: options.directLineSecret || 'YOUR_DIRECT_LINE_SECRET',
            botId: options.botId || 'YOUR_BOT_ID',
            position: options.position || 'bottom-right',
            theme: options.theme || 'care-placement',
            autoOpen: options.autoOpen || false,
            ...options
        };
        
        this.isOpen = false;
        this.isInitialized = false;
        this.conversationId = null;
        this.token = null;
        
        this.init();
    }
    
    async init() {
        this.createWidget();
        this.attachEventListeners();
        
        if (this.options.autoOpen) {
            await this.openChat();
        }
    }
    
    createWidget() {
        // Create widget container
        const widget = document.createElement('div');
        widget.id = 'copilot-widget';
        widget.className = `copilot-widget ${this.options.position}`;
        
        widget.innerHTML = `
            <div class="copilot-toggle" id="copilot-toggle">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h4l4 4 4-4h4c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
                </svg>
                <span class="copilot-badge" id="copilot-badge" style="display: none;">1</span>
            </div>
            
            <div class="copilot-window" id="copilot-window">
                <div class="copilot-header">
                    <div class="copilot-title">
                        <h4>🏥 Care Placement Assistant</h4>
                        <p>Ask me anything about care options</p>
                    </div>
                    <button class="copilot-close" id="copilot-close">×</button>
                </div>
                <div class="copilot-body" id="copilot-body">
                    <div class="copilot-loading">
                        <div class="loading-spinner"></div>
                        <p>Connecting to assistant...</p>
                    </div>
                </div>
                <div class="copilot-footer">
                    <small>Powered by Microsoft Copilot Studio</small>
                </div>
            </div>
        `;
        
        document.body.appendChild(widget);
        this.addStyles();
    }
    
    addStyles() {
        const styles = `
            .copilot-widget {
                position: fixed;
                z-index: 10000;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }
            
            .copilot-widget.bottom-right {
                bottom: 20px;
                right: 20px;
            }
            
            .copilot-widget.bottom-left {
                bottom: 20px;
                left: 20px;
            }
            
            .copilot-toggle {
                width: 60px;
                height: 60px;
                border-radius: 50%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                transition: all 0.3s ease;
                position: relative;
            }
            
            .copilot-toggle:hover {
                transform: scale(1.1);
                box-shadow: 0 6px 20px rgba(0,0,0,0.2);
            }
            
            .copilot-badge {
                position: absolute;
                top: -5px;
                right: -5px;
                background: #ff4757;
                color: white;
                border-radius: 50%;
                width: 20px;
                height: 20px;
                font-size: 12px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: bold;
            }
            
            .copilot-window {
                position: absolute;
                bottom: 70px;
                right: 0;
                width: 380px;
                height: 600px;
                background: white;
                border-radius: 12px;
                box-shadow: 0 8px 30px rgba(0,0,0,0.15);
                display: none;
                flex-direction: column;
                overflow: hidden;
                border: 1px solid #e0e0e0;
            }
            
            .copilot-widget.bottom-left .copilot-window {
                right: auto;
                left: 0;
            }
            
            .copilot-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 16px 20px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .copilot-title h4 {
                margin: 0;
                font-size: 16px;
                font-weight: 600;
            }
            
            .copilot-title p {
                margin: 4px 0 0 0;
                font-size: 12px;
                opacity: 0.9;
            }
            
            .copilot-close {
                background: none;
                border: none;
                color: white;
                font-size: 24px;
                cursor: pointer;
                padding: 0;
                width: 30px;
                height: 30px;
                display: flex;
                align-items: center;
                justify-content: center;
                border-radius: 50%;
                transition: background 0.2s;
            }
            
            .copilot-close:hover {
                background: rgba(255,255,255,0.2);
            }
            
            .copilot-body {
                flex: 1;
                overflow: hidden;
                position: relative;
            }
            
            .copilot-loading {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100%;
                color: #666;
            }
            
            .loading-spinner {
                width: 40px;
                height: 40px;
                border: 3px solid #f3f3f3;
                border-top: 3px solid #667eea;
                border-radius: 50%;
                animation: spin 1s linear infinite;
                margin-bottom: 16px;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            .copilot-footer {
                padding: 8px 16px;
                background: #f8f9fa;
                border-top: 1px solid #e0e0e0;
                text-align: center;
            }
            
            .copilot-footer small {
                color: #666;
                font-size: 11px;
            }
            
            @media (max-width: 480px) {
                .copilot-window {
                    width: calc(100vw - 40px);
                    height: calc(100vh - 140px);
                    bottom: 70px;
                    right: 20px;
                }
                
                .copilot-widget.bottom-left .copilot-window {
                    left: 20px;
                    right: auto;
                }
            }
        `;
        
        const styleSheet = document.createElement('style');
        styleSheet.textContent = styles;
        document.head.appendChild(styleSheet);
    }
    
    attachEventListeners() {
        const toggle = document.getElementById('copilot-toggle');
        const close = document.getElementById('copilot-close');
        
        toggle.addEventListener('click', () => this.toggleChat());
        close.addEventListener('click', () => this.closeChat());
        
        // Close on escape key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.isOpen) {
                this.closeChat();
            }
        });
    }
    
    async toggleChat() {
        if (this.isOpen) {
            this.closeChat();
        } else {
            await this.openChat();
        }
    }
    
    async openChat() {
        const window = document.getElementById('copilot-window');
        window.style.display = 'flex';
        this.isOpen = true;
        
        // Hide notification badge
        const badge = document.getElementById('copilot-badge');
        badge.style.display = 'none';
        
        if (!this.isInitialized) {
            await this.initializeCopilot();
        }
    }
    
    closeChat() {
        const window = document.getElementById('copilot-window');
        window.style.display = 'none';
        this.isOpen = false;
    }
    
    async initializeCopilot() {
        try {
            // Get Direct Line token
            await this.getDirectLineToken();
            
            // Initialize Web Chat
            await this.loadWebChat();
            
            this.isInitialized = true;
        } catch (error) {
            console.error('Failed to initialize Copilot:', error);
            this.showError('Failed to connect to assistant. Please try again later.');
        }
    }
    
    async getDirectLineToken() {
        const response = await fetch('https://directline.botframework.com/v3/directline/tokens/generate', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.options.directLineSecret}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to get Direct Line token');
        }
        
        const data = await response.json();
        this.token = data.token;
        this.conversationId = data.conversationId;
    }
    
    async loadWebChat() {
        // Load Web Chat SDK if not already loaded
        if (!window.WebChat) {
            await this.loadScript('https://cdn.botframework.com/botframework-webchat/latest/webchat.js');
        }
        
        const body = document.getElementById('copilot-body');
        body.innerHTML = '<div id="webchat" style="height: 100%;"></div>';
        
        window.WebChat.renderWebChat({
            directLine: window.WebChat.createDirectLine({ token: this.token }),
            userID: 'user-' + Date.now(),
            username: 'Care Placement User',
            locale: 'en-US',
            styleOptions: {
                backgroundColor: 'white',
                primaryFont: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
                bubbleBackground: '#f0f8ff',
                bubbleFromUserBackground: '#667eea',
                bubbleFromUserTextColor: 'white'
            }
        }, document.getElementById('webchat'));
    }
    
    loadScript(src) {
        return new Promise((resolve, reject) => {
            const script = document.createElement('script');
            script.src = src;
            script.onload = resolve;
            script.onerror = reject;
            document.head.appendChild(script);
        });
    }
    
    showError(message) {
        const body = document.getElementById('copilot-body');
        body.innerHTML = `
            <div style="padding: 20px; text-align: center; color: #666;">
                <p>⚠️ ${message}</p>
                <button onclick="location.reload()" style="margin-top: 10px; padding: 8px 16px; background: #667eea; color: white; border: none; border-radius: 4px; cursor: pointer;">
                    Retry
                </button>
            </div>
        `;
    }
    
    // Public methods for integration
    sendMessage(text, context = {}) {
        if (this.isInitialized && window.WebChat) {
            window.WebChat.store.dispatch({
                type: 'WEB_CHAT/SEND_MESSAGE',
                payload: { 
                    text,
                    channelData: context
                }
            });
            
            if (!this.isOpen) {
                this.openChat();
            }
        }
    }
    
    showNotification() {
        const badge = document.getElementById('copilot-badge');
        badge.style.display = 'flex';
    }
    
    setContext(context) {
        // Send context to the bot
        this.sendMessage('', { context, type: 'context' });
    }
}

// Auto-initialize if configuration is provided
document.addEventListener('DOMContentLoaded', () => {
    // Check if Copilot configuration exists
    if (window.copilotConfig) {
        window.copilotWidget = new CopilotWidget(window.copilotConfig);
    }
});

// Export for manual initialization
window.CopilotWidget = CopilotWidget;
