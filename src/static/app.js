// ===== Application State =====
const state = {
    isConnected: false,
    isStreaming: false,
    history: [],
    sessionId: generateSessionId(),
};

// ===== DOM Elements =====
const elements = {
    statusIndicator: document.getElementById('status-indicator'),
    statusText: document.getElementById('status-text'),
    chatMessages: document.getElementById('chat-messages'),
    messageInput: document.getElementById('message-input'),
    sendButton: document.getElementById('send-button'),
    ragToggle: document.getElementById('rag-toggle'),
    clearButton: document.getElementById('clear-button'),
    uploadButton: document.getElementById('upload-button'),
    fileInput: document.getElementById('file-input'),
    refreshStatsButton: document.getElementById('refresh-stats-button'),
    chunkCount: document.getElementById('chunk-count'),
    kbStatus: document.getElementById('kb-status'),
    guardrailModel: document.getElementById('guardrail-model'),
    generationModel: document.getElementById('generation-model'),
    ragTopK: document.getElementById('rag-topk'),
    toast: document.getElementById('toast'),
};

// ===== Utility Functions =====
function generateSessionId() {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

function showToast(message, type = 'success') {
    elements.toast.textContent = message;
    elements.toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        elements.toast.classList.remove('show');
    }, 3000);
}

function scrollToBottom() {
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

function formatTimestamp(date) {
    return date.toLocaleTimeString('zh-TW', { hour: '2-digit', minute: '2-digit' });
}

// ===== Message Rendering =====
function createMessageElement(role, content, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);
    
    // Add sources if available
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';
        sourcesDiv.innerHTML = '<strong>📚 參考來源:</strong>';
        
        sources.forEach((source, index) => {
            const sourceItem = document.createElement('div');
            sourceItem.className = 'source-item';
            sourceItem.innerHTML = `
                <strong>來源 ${index + 1}</strong> (相似度: ${(source.similarity * 100).toFixed(1)}%)<br>
                ${source.content}
            `;
            sourcesDiv.appendChild(sourceItem);
        });
        
        contentDiv.appendChild(sourcesDiv);
    }
    
    return messageDiv;
}

function addMessage(role, content, sources = null) {
    // Remove welcome message if exists
    const welcome = elements.chatMessages.querySelector('.welcome-message');
    if (welcome) {
        welcome.remove();
    }
    
    const messageElement = createMessageElement(role, content, sources);
    elements.chatMessages.appendChild(messageElement);
    scrollToBottom();
    
    // Update history
    state.history.push({ role, content, timestamp: new Date().toISOString() });
}

function createTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant typing';
    typingDiv.id = 'typing-indicator';
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = '🤖';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.innerHTML = `
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
    `;
    
    contentDiv.appendChild(indicator);
    typingDiv.appendChild(avatar);
    typingDiv.appendChild(contentDiv);
    
    return typingDiv;
}

function showTypingIndicator() {
    const indicator = createTypingIndicator();
    elements.chatMessages.appendChild(indicator);
    scrollToBottom();
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) {
        indicator.remove();
    }
}

// ===== API Functions =====
async function checkHealth() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        if (data.status === 'healthy') {
            state.isConnected = true;
            elements.statusIndicator.className = 'status-indicator online';
            elements.statusText.textContent = 'Online';
            return true;
        }
    } catch (error) {
        state.isConnected = false;
        elements.statusIndicator.className = 'status-indicator offline';
        elements.statusText.textContent = 'Offline';
        return false;
    }
}

async function fetchApiInfo() {
    try {
        const response = await fetch('/api/info');
        const data = await response.json();
        
        elements.guardrailModel.textContent = data.models.guardrail;
        elements.generationModel.textContent = data.models.generation;
        elements.ragTopK.textContent = data.config.rag_top_k;
    } catch (error) {
        console.error('Failed to fetch API info:', error);
    }
}

async function fetchKnowledgeStats() {
    try {
        const response = await fetch('/api/knowledge/stats');
        const data = await response.json();
        
        elements.chunkCount.textContent = data.total_chunks;
        elements.kbStatus.textContent = data.status === 'healthy' ? '✅ 正常' : '⚠️ 空白';
        
        showToast('統計資料已更新', 'success');
    } catch (error) {
        console.error('Failed to fetch knowledge stats:', error);
        showToast('無法載入統計資料', 'error');
    }
}

async function sendMessageStream(message, useRag) {
    state.isStreaming = true;
    elements.sendButton.disabled = true;
    elements.messageInput.disabled = true;
    
    // Add user message
    addMessage('user', message);
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        const response = await fetch('/api/chat/stream', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                session_id: state.sessionId,
                history: state.history.slice(-10), // Send last 10 messages
                use_rag: useRag,
            }),
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        // Remove typing indicator
        removeTypingIndicator();
        
        // Create assistant message element for streaming
        const messageDiv = createMessageElement('assistant', '');
        elements.chatMessages.appendChild(messageDiv);
        scrollToBottom();
        
        const contentDiv = messageDiv.querySelector('.message-content');
        let fullResponse = '';
        
        // Process SSE stream
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');
            
            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = JSON.parse(line.slice(6));
                    
                    if (data.type === 'chunk') {
                        fullResponse += data.content;
                        contentDiv.textContent = fullResponse;
                        scrollToBottom();
                    } else if (data.type === 'done') {
                        // Streaming complete
                        state.history.push({
                            role: 'assistant',
                            content: fullResponse,
                            timestamp: new Date().toISOString(),
                        });
                    } else if (data.type === 'error') {
                        // Handle error
                        removeTypingIndicator();
                        messageDiv.remove();
                        
                        const errorMsg = createMessageElement('assistant', 
                            `⚠️ ${data.message}`);
                        errorMsg.classList.add('error');
                        elements.chatMessages.appendChild(errorMsg);
                        
                        showToast(data.message, 'error');
                    }
                }
            }
        }
        
    } catch (error) {
        console.error('Streaming error:', error);
        removeTypingIndicator();
        showToast('發送訊息失敗: ' + error.message, 'error');
    } finally {
        state.isStreaming = false;
        elements.sendButton.disabled = false;
        elements.messageInput.disabled = false;
        elements.messageInput.focus();
    }
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        showToast('上傳中...', 'warning');
        
        const response = await fetch('/api/knowledge/upload', {
            method: 'POST',
            body: formData,
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast(`成功上傳！建立了 ${data.chunks_created} 個知識塊`, 'success');
            await fetchKnowledgeStats();
        } else {
            throw new Error(data.detail || '上傳失敗');
        }
    } catch (error) {
        console.error('Upload error:', error);
        showToast('上傳失敗: ' + error.message, 'error');
    }
}

// ===== Event Handlers =====
function handleSendMessage() {
    const message = elements.messageInput.value.trim();
    
    if (!message || state.isStreaming) {
        return;
    }
    
    const useRag = elements.ragToggle.checked;
    
    // Clear input
    elements.messageInput.value = '';
    elements.messageInput.style.height = 'auto';
    
    // Send message
    sendMessageStream(message, useRag);
}

function handleClearChat() {
    if (confirm('確定要清除所有對話嗎？')) {
        state.history = [];
        elements.chatMessages.innerHTML = `
            <div class="welcome-message">
                <h2>👋 對話已清除！</h2>
                <p>開始新的對話吧！</p>
            </div>
        `;
        showToast('對話已清除', 'success');
    }
}

function handleInputKeydown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSendMessage();
    }
}

function handleInputAutoResize() {
    elements.messageInput.style.height = 'auto';
    elements.messageInput.style.height = elements.messageInput.scrollHeight + 'px';
}

// ===== Event Listeners =====
elements.sendButton.addEventListener('click', handleSendMessage);
elements.messageInput.addEventListener('keydown', handleInputKeydown);
elements.messageInput.addEventListener('input', handleInputAutoResize);
elements.clearButton.addEventListener('click', handleClearChat);
elements.refreshStatsButton.addEventListener('click', fetchKnowledgeStats);

elements.uploadButton.addEventListener('click', () => {
    elements.fileInput.click();
});

elements.fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        uploadFile(file);
        e.target.value = ''; // Reset input
    }
});

// ===== Initialization =====
async function initialize() {
    console.log('🍿 Initializing Popcorn...');
    
    // Check health
    const isHealthy = await checkHealth();
    if (!isHealthy) {
        showToast('無法連接到伺服器', 'error');
    }
    
    // Fetch initial data
    await fetchApiInfo();
    await fetchKnowledgeStats();
    
    // Focus input
    elements.messageInput.focus();
    
    console.log('✅ Popcorn initialized!');
}

// Start application
initialize();
