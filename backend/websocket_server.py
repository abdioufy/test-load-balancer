#!/usr/bin/env python3
import asyncio
import json
import os
import time
from datetime import datetime
from websockets.server import serve

# Ensemble pour suivre les connexions actives
active_connections = set()

# Compteurs globaux
message_counter = 0
auto_counter = 0

# Récupérer le nom du backend depuis l'environnement
BACKEND_NAME = os.getenv('BACKEND_NAME', 'unknown')

async def broadcast_counters():
    """Diffuse les compteurs à tous les clients connectés toutes les secondes"""
    global auto_counter

    while True:
        if active_connections:
            auto_counter += 1

            message = json.dumps({
                'type': 'counters',
                'backend': BACKEND_NAME,
                'timestamp': datetime.now().isoformat(),
                'counters': {
                    'active_connections': len(active_connections),
                    'auto_counter': auto_counter,
                    'messages_received': message_counter
                }
            })

            # Envoyer à toutes les connexions actives
            dead_connections = set()
            for websocket in active_connections:
                try:
                    await websocket.send(message)
                except Exception:
                    dead_connections.add(websocket)

            # Nettoyer les connexions mortes
            active_connections.difference_update(dead_connections)

        await asyncio.sleep(1)

async def handle_client(websocket):
    """Gère une connexion client WebSocket"""
    global message_counter

    # Ajouter la connexion à l'ensemble des connexions actives
    active_connections.add(websocket)
    print(f"[{BACKEND_NAME}] New WebSocket connection. Active connections: {len(active_connections)}")

    try:
        # Envoyer un message de bienvenue
        welcome_message = json.dumps({
            'type': 'welcome',
            'backend': BACKEND_NAME,
            'timestamp': datetime.now().isoformat(),
            'message': f'Connected to {BACKEND_NAME}'
        })
        await websocket.send(welcome_message)

        # Boucle pour recevoir les messages du client
        async for message in websocket:
            message_counter += 1
            print(f"[{BACKEND_NAME}] Received message: {message}")

            try:
                data = json.loads(message)

                # Gérer les différents types de messages
                if data.get('type') == 'ping':
                    # Répondre au ping avec un pong
                    pong_message = json.dumps({
                        'type': 'pong',
                        'backend': BACKEND_NAME,
                        'timestamp': datetime.now().isoformat(),
                        'original_message': data.get('message', '')
                    })
                    await websocket.send(pong_message)

                elif data.get('type') == 'message':
                    # Echo du message
                    echo_message = json.dumps({
                        'type': 'echo',
                        'backend': BACKEND_NAME,
                        'timestamp': datetime.now().isoformat(),
                        'original_message': data.get('message', '')
                    })
                    await websocket.send(echo_message)

            except json.JSONDecodeError:
                # Si ce n'est pas du JSON, traiter comme un message texte simple
                response = json.dumps({
                    'type': 'echo',
                    'backend': BACKEND_NAME,
                    'timestamp': datetime.now().isoformat(),
                    'original_message': message
                })
                await websocket.send(response)

    except Exception as e:
        print(f"[{BACKEND_NAME}] Error: {e}")
    finally:
        # Retirer la connexion de l'ensemble des connexions actives
        active_connections.discard(websocket)
        print(f"[{BACKEND_NAME}] WebSocket connection closed. Active connections: {len(active_connections)}")

async def main():
    """Point d'entrée principal du serveur WebSocket"""
    print(f"[{BACKEND_NAME}] Starting WebSocket server on port 8765...")

    # Démarrer la tâche de diffusion des compteurs
    asyncio.create_task(broadcast_counters())

    # Démarrer le serveur WebSocket
    async with serve(handle_client, "0.0.0.0", 8765):
        print(f"[{BACKEND_NAME}] WebSocket server running on ws://0.0.0.0:8765")
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n[{BACKEND_NAME}] WebSocket server stopped.")
