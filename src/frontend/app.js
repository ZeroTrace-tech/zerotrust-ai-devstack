const API_BASE = '/api';
let authToken = localStorage.getItem('authToken');

// ===== AUTH =====
async function login() {
    try {
        const res = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: 'dev', password: 'dev123' })
        });
        const data = await res.json();
        authToken = data.token;
        localStorage.setItem('authToken', authToken);
    } catch (e) {
        console.error('Login failed:', e);
    }
}

// ===== TABS =====
function showTab(tabName) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
}

// ===== CHAT AI =====
async function sendMessage() {
    const input = document.getElementById('chat-input');
    const messages = document.getElementById('chat-messages');
    const prompt = input.value.trim();
    
    if (!prompt) return;
    
    // Mostrar mensaje del usuario
    messages.innerHTML += `<div class="message user">${escapeHtml(prompt)}</div>`;
    input.value = '';
    
    // Loading
    const loadingId = 'loading-' + Date.now();
    messages.innerHTML += `<div class="message ai loading" id="${loadingId}">Pensando...</div>`;
    messages.scrollTop = messages.scrollHeight;
    
    try {
        const res = await fetch(`${API_BASE}/completions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ prompt, max_tokens: 256, temperature: 0.7 })
        });
        
        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let fullResponse = '';
        
        document.getElementById(loadingId).textContent = '';
        
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value);
            const lines = chunk.split('\n').filter(l => l.startsWith('data: '));
            
            for (const line of lines) {
                const token = line.replace('data: ', '');
                if (token === '[DONE]') continue;
                fullResponse += token;
                document.getElementById(loadingId).textContent = fullResponse;
            }
        }
        
        messages.scrollTop = messages.scrollHeight;
    } catch (e) {
        document.getElementById(loadingId).textContent = 'Error: ' + e.message;
    }
}

// ===== CODE ANALYSIS =====
async function analyzeCode() {
    const code = document.getElementById('code-input').value;
    const result = document.getElementById('analysis-result');
    
    if (!code.trim()) {
        result.textContent = 'Por favor ingresa código para analizar';
        return;
    }
    
    result.innerHTML = '<span class="loading">Analizando...</span>';
    
    try {
        const res = await fetch(`${API_BASE}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ code })
        });
        
        const data = await res.json();
        result.innerHTML = `
            <strong>Issues encontrados:</strong> ${data.issues_count}<br>
            <strong>Security Score:</strong> ${data.security_score}/100<br><br>
            <strong>Detalles:</strong><br>
            ${data.issues.map(i => `• [${i.severity}] ${i.message} (línea ${i.line})`).join('<br>')}
        `;
    } catch (e) {
        result.textContent = 'Error: ' + e.message;
    }
}

// ===== LOGS =====
async function loadLogs() {
    const output = document.getElementById('logs-output');
    output.innerHTML = '<span class="loading">Cargando logs...</span>';
    
    try {
        const res = await fetch(`${API_BASE}/logs?limit=100`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        const data = await res.json();
        output.textContent = data.logs.join('\n');
    } catch (e) {
        output.textContent = 'Error: ' + e.message;
    }
}

// ===== UTILS =====
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ===== INIT =====
if (!authToken) {
    login();
}
