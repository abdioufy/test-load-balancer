import streamlit as st
import socket
import os
import time
from datetime import datetime

# Configuration de la page
st.set_page_config(
    page_title="Load Balancer Test",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Récupérer les informations du backend
BACKEND_NAME = os.getenv('BACKEND_NAME', socket.gethostname())
hostname = socket.gethostname()
container_ip = socket.gethostbyname(hostname)

# Couleurs par backend
COLORS = {
    'backend1': '#e74c3c',
    'backend2': '#3498db',
    'backend3': '#2ecc71'
}
background_color = COLORS.get(BACKEND_NAME, '#95a5a6')

# CSS personnalisé avec la couleur du backend
st.markdown(f"""
<style>
    .stApp {{
        background: linear-gradient(135deg, {background_color} 0%, {background_color}dd 100%);
    }}
    .main-header {{
        background: rgba(0, 0, 0, 0.2);
        padding: 30px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }}
    .main-header h1 {{
        color: white;
        font-size: 3em;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
        margin: 0;
    }}
    .main-header p {{
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.2em;
        margin: 10px 0 0 0;
    }}
    .info-card {{
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.18);
        color: white;
    }}
    .info-card h3 {{
        margin-top: 0;
        border-bottom: 2px solid rgba(255, 255, 255, 0.3);
        padding-bottom: 10px;
    }}
    .metric-value {{
        font-size: 2em;
        font-weight: bold;
        color: white;
    }}
    .badge {{
        display: inline-block;
        padding: 5px 15px;
        background: rgba(0, 0, 0, 0.3);
        border-radius: 15px;
        font-size: 0.9em;
        margin-left: 10px;
        color: white;
    }}
    .stButton>button {{
        background: rgba(255, 255, 255, 0.2);
        color: white;
        border: 2px solid rgba(255, 255, 255, 0.3);
        border-radius: 5px;
        padding: 12px 25px;
        font-size: 1em;
        transition: all 0.3s ease;
    }}
    .stButton>button:hover {{
        background: rgba(255, 255, 255, 0.3);
        transform: translateY(-2px);
    }}
    div[data-testid="stMetricValue"] {{
        color: white;
        font-size: 2em;
    }}
    div[data-testid="stMetricLabel"] {{
        color: rgba(255, 255, 255, 0.8);
    }}
    .alert-box {{
        background: rgba(0, 0, 0, 0.3);
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #f39c12;
        margin: 20px 0;
        color: white;
    }}
    .success-box {{
        background: rgba(0, 0, 0, 0.3);
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2ecc71;
        margin: 20px 0;
        color: white;
    }}
    .timestamp {{
        font-size: 0.9em;
        opacity: 0.8;
        font-family: monospace;
    }}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown(f"""
<div class="main-header">
    <h1>🚀 {BACKEND_NAME}</h1>
    <p>Test de Load Balancing avec Sticky Sessions</p>
    <p class="timestamp">Dernière mise à jour: {datetime.now().strftime('%H:%M:%S')}</p>
</div>
""", unsafe_allow_html=True)

# Informations du container
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown("### 🖥️ Informations Container")
    st.metric("Hostname", hostname)
    st.metric("IP du Container", container_ip)
    st.metric("Couleur", background_color)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown("### 📊 Statistiques")

    # Compteur de requêtes HTTP
    counter_file = '/tmp/http_counter.txt'
    try:
        if os.path.exists(counter_file):
            with open(counter_file, 'r') as f:
                counter = int(f.read())
        else:
            counter = 0
        counter += 1
        with open(counter_file, 'w') as f:
            f.write(str(counter))
    except:
        counter = 1

    st.metric("Requêtes HTTP traitées", counter)
    st.metric("Backend Name", BACKEND_NAME)
    st.metric("Temps", datetime.now().strftime('%H:%M:%S'))
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown("### 🎯 Sticky Session Info")

    st.write(f"**Backend:** {BACKEND_NAME}")
    st.write(f"**Color Code:** {background_color}")

    # Détection du port pour savoir quelle méthode
    port_info = st.query_params
    st.write("**💡 Pour tester les sticky sessions:**")
    st.write("• Rafraîchissez la page (F5)")
    st.write("• Observez si la couleur change")

    st.markdown('</div>', unsafe_allow_html=True)

# Section explicative
st.markdown("---")
st.markdown("## 🔬 Test de Sticky Session")

# Détection de la méthode basée sur le comportement observé
info_col1, info_col2 = st.columns(2)

with info_col1:
    st.markdown("""
    <div class="success-box">
        <h3>✅ Avec Sticky Session (IP Hash / Cookie)</h3>
        <p><strong>Port 8080 ou 8081</strong></p>
        <ul>
            <li>La couleur reste <strong>LA MÊME</strong> à chaque refresh</li>
            <li>Vous restez toujours sur le même backend</li>
            <li>Le compteur augmente sur UN SEUL backend</li>
            <li>Les WebSockets de Streamlit fonctionnent ✅</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with info_col2:
    st.markdown("""
    <div class="alert-box">
        <h3>⚠️ Sans Sticky Session (Round Robin)</h3>
        <p><strong>Port 8082</strong></p>
        <ul>
            <li>La couleur <strong>CHANGE</strong> à chaque refresh</li>
            <li>Rouge → Bleu → Vert → Rouge...</li>
            <li>Le compteur augmente sur PLUSIEURS backends</li>
            <li>Les WebSockets peuvent être coupés ❌</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# Section WebSocket temps réel
st.markdown("## 🔌 Test WebSocket Temps Réel")

websocket_html = """
<div style="background: rgba(255, 255, 255, 0.15); padding: 25px; border-radius: 10px; margin: 20px 0; color: white;">
    <div style="margin-bottom: 20px;">
        <span id="ws-status-indicator" style="display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 8px; background: #f39c12; box-shadow: 0 0 10px #f39c12; animation: pulse 2s infinite;"></span>
        <strong id="ws-status-text">Connexion...</strong>
        <span id="ws-backend-info" style="margin-left: 15px;"></span>
    </div>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0;">
        <div style="background: rgba(0, 0, 0, 0.2); padding: 15px; border-radius: 8px; text-align: center;">
            <div style="opacity: 0.8; font-size: 0.9em;">Connexions Actives</div>
            <div id="ws-active-connections" style="font-size: 2em; font-weight: bold;">0</div>
        </div>
        <div style="background: rgba(0, 0, 0, 0.2); padding: 15px; border-radius: 8px; text-align: center;">
            <div style="opacity: 0.8; font-size: 0.9em;">Compteur Auto</div>
            <div id="ws-auto-counter" style="font-size: 2em; font-weight: bold;">0</div>
        </div>
        <div style="background: rgba(0, 0, 0, 0.2); padding: 15px; border-radius: 8px; text-align: center;">
            <div style="opacity: 0.8; font-size: 0.9em;">Messages Reçus</div>
            <div id="ws-messages-received" style="font-size: 2em; font-weight: bold;">0</div>
        </div>
    </div>

    <div style="margin: 20px 0;">
        <button onclick="sendPing()" id="send-ping-btn" disabled style="background: rgba(255, 255, 255, 0.2); color: white; border: 2px solid rgba(255, 255, 255, 0.3); border-radius: 5px; padding: 12px 25px; font-size: 1em; cursor: pointer; margin-right: 10px;">
            📤 Envoyer Ping
        </button>
        <button onclick="clearMessages()" style="background: rgba(255, 255, 255, 0.2); color: white; border: 2px solid rgba(255, 255, 255, 0.3); border-radius: 5px; padding: 12px 25px; font-size: 1em; cursor: pointer;">
            🗑️ Effacer
        </button>
    </div>

    <h4 style="margin: 20px 0 10px 0;">📜 Historique:</h4>
    <div id="ws-messages" style="background: rgba(0, 0, 0, 0.3); border-radius: 5px; padding: 15px; max-height: 200px; overflow-y: auto; font-family: monospace; font-size: 0.85em;">
        <div style="opacity: 0.5; text-align: center;">En attente...</div>
    </div>
</div>

<style>
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}
</style>

<script>
let ws = null;
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;

const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${protocol}//${window.location.host}/ws`;

function connectWebSocket() {
    updateStatus('connecting', 'Connexion...');
    console.log('Connecting to:', wsUrl);

    ws = new WebSocket(wsUrl);

    ws.onopen = function() {
        console.log('WebSocket connected');
        reconnectAttempts = 0;
        updateStatus('connected', 'Connecté');
        document.getElementById('send-ping-btn').disabled = false;
        addMessage('system', '✅ Connexion WebSocket établie');
    };

    ws.onmessage = function(event) {
        try {
            const data = JSON.parse(event.data);

            if (data.type === 'counters') {
                document.getElementById('ws-active-connections').textContent = data.counters.active_connections;
                document.getElementById('ws-auto-counter').textContent = data.counters.auto_counter;
                document.getElementById('ws-messages-received').textContent = data.counters.messages_received;
                document.getElementById('ws-backend-info').innerHTML =
                    `<span style="background: rgba(0,0,0,0.3); padding: 5px 15px; border-radius: 15px;">Backend: ${data.backend}</span>`;
            } else if (data.type === 'welcome') {
                addMessage('received', `👋 ${data.message}`, data.timestamp);
            } else if (data.type === 'pong') {
                addMessage('received', `🏓 Pong de ${data.backend}`, data.timestamp);
            }
        } catch (e) {
            console.error('Error parsing:', e);
        }
    };

    ws.onerror = function(error) {
        console.error('WebSocket error:', error);
        addMessage('system', '❌ Erreur WebSocket');
    };

    ws.onclose = function(event) {
        console.log('WebSocket closed:', event.code);
        updateStatus('disconnected', 'Déconnecté');
        document.getElementById('send-ping-btn').disabled = true;
        document.getElementById('ws-backend-info').innerHTML = '';
        addMessage('system', `❌ Connexion fermée (code: ${event.code})`);

        if (reconnectAttempts < maxReconnectAttempts) {
            reconnectAttempts++;
            const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 10000);
            addMessage('system', `🔄 Reconnexion dans ${delay/1000}s... (${reconnectAttempts}/${maxReconnectAttempts})`);
            setTimeout(connectWebSocket, delay);
        }
    };
}

function updateStatus(status, text) {
    const indicator = document.getElementById('ws-status-indicator');
    const statusText = document.getElementById('ws-status-text');

    const colors = {
        connected: '#2ecc71',
        disconnected: '#e74c3c',
        connecting: '#f39c12'
    };

    indicator.style.background = colors[status];
    indicator.style.boxShadow = `0 0 10px ${colors[status]}`;
    statusText.textContent = text;
}

function addMessage(type, message, timestamp) {
    const messagesDiv = document.getElementById('ws-messages');

    if (messagesDiv.querySelector('div[style*="opacity"]')) {
        messagesDiv.innerHTML = '';
    }

    const messageDiv = document.createElement('div');
    messageDiv.style.cssText = 'padding: 5px; margin: 5px 0; border-left: 3px solid rgba(255,255,255,0.3); padding-left: 10px;';

    const time = timestamp ? new Date(timestamp).toLocaleTimeString() : new Date().toLocaleTimeString();
    messageDiv.innerHTML = `<span style="opacity: 0.6;">[${time}]</span> ${message}`;

    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function sendPing() {
    if (ws && ws.readyState === WebSocket.OPEN) {
        const message = {
            type: 'ping',
            message: 'Hello!',
            timestamp: new Date().toISOString()
        };
        ws.send(JSON.stringify(message));
        addMessage('sent', '🏓 Ping envoyé');
    }
}

function clearMessages() {
    document.getElementById('ws-messages').innerHTML =
        '<div style="opacity: 0.5; text-align: center;">Effacé</div>';
}

// Auto-connect
setTimeout(connectWebSocket, 1000);

// Cleanup
window.addEventListener('beforeunload', function() {
    if (ws) ws.close();
});
</script>
"""

st.components.v1.html(websocket_html, height=500, scrolling=False)

# Instructions de test
st.markdown("---")
st.markdown("## 🧪 Comment tester")

test_col1, test_col2, test_col3 = st.columns(3)

with test_col1:
    st.markdown("""
    ### 1️⃣ Ouvrir 3 onglets
    - `http://localhost:8082` (Round Robin)
    - `http://localhost:8080` (IP Hash)
    - `http://localhost:8081` (Cookie)
    """)

with test_col2:
    st.markdown("""
    ### 2️⃣ Rafraîchir les pages
    - Appuyez sur F5 ou Cmd+R
    - Observez les couleurs
    - Regardez les compteurs
    """)

with test_col3:
    st.markdown("""
    ### 3️⃣ Observer la différence
    - Port 8082: Couleur CHANGE ❌
    - Port 8080/8081: Couleur FIXE ✅
    - C'est la preuve du sticky!
    """)

# Bouton de rafraîchissement automatique
st.markdown("---")
auto_refresh = st.checkbox("🔄 Auto-refresh toutes les 2 secondes", value=False)

if auto_refresh:
    st.info("🔄 La page se rafraîchit automatiquement... Observez le backend et le compteur !")
    time.sleep(2)
    st.rerun()

# Note technique
with st.expander("📝 Note technique sur les WebSockets"):
    st.markdown("""
    ### WebSockets et Streamlit

    **Streamlit utilise déjà des WebSockets!**
    - Le endpoint `/_stcore/stream` est une connexion WebSocket
    - Si vous êtes ici et que la page fonctionne → le sticky session fonctionne!
    - Sur Round Robin (port 8082), Streamlit peut avoir des problèmes de connexion

    **Test pratique:**
    1. Ouvrez la console du navigateur (F12)
    2. Allez dans Network → WS (WebSockets)
    3. Rafraîchissez la page
    4. Vous verrez la connexion WebSocket Streamlit

    **Ce que vous devriez observer:**
    - **Port 8082 (Round Robin)**: Connexion peut se fermer/rouvrir
    - **Port 8080/8081 (Sticky)**: Connexion stable

    C'est exactement le même problème que n'importe quelle application WebSocket aurait!
    """)

# Footer
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; opacity: 0.7; padding: 20px;">
    <p>Backend actuel: <strong>{BACKEND_NAME}</strong> | Couleur: <strong>{background_color}</strong></p>
    <p>Rafraîchissez la page pour tester le load balancing!</p>
</div>
""", unsafe_allow_html=True)
