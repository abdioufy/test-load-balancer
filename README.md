# Test de Load Balancing et Sticky Sessions avec Nginx + Streamlit

Ce projet vous permet de tester et comparer trois méthodes de load balancing avec nginx, avec une interface **Streamlit** et des **WebSockets** en temps réel :
- **Round Robin** : distribution équitable SANS sticky session (les WebSockets cassent !)
- **IP Hash** : sticky session basée sur l'adresse IP du client
- **Cookie-based** : sticky session basée sur un cookie

## 🏗️ Architecture

```
                         ┌─────────────────────┐
                         │   Client Browser    │
                         └──────────┬──────────┘
                                    │
         ┌──────────────────────────┼──────────────────────────┐
         │                          │                          │
  ┌──────▼───────┐          ┌───────▼────────┐       ┌────────▼─────────┐
  │Load Balancer │          │ Load Balancer  │       │  Load Balancer   │
  │ (Round Robin)│          │   (IP Hash)    │       │    (Cookie)      │
  │  Port 8082   │          │   Port 8080    │       │    Port 8081     │
  └──────┬───────┘          └───────┬────────┘       └────────┬─────────┘
         │                          │                          │
         └──────────────────────────┼──────────────────────────┘
                                    │
         ┌──────────────────────────┼──────────────────────────┐
         │                          │                          │
     ┌───▼────┐                ┌───▼────┐                ┌───▼────┐
     │Backend1│                │Backend2│                │Backend3│
     │Streamlit│               │Streamlit│               │Streamlit│
     │Port 8501│               │Port 8501│               │Port 8501│
     │   +    │                │   +    │                │   +    │
     │  WS    │                │  WS    │                │  WS    │
     │Port 8765│               │Port 8765│               │Port 8765│
     │  Red   │                │  Blue  │                │ Green  │
     └────────┘                └────────┘                └────────┘
```

## 🚀 Stack Technique

- **Frontend**: Streamlit (Python)
- **Backend**: Streamlit (Python)
- **WebSocket**: Python websockets
- **Load Balancer**: Nginx
- **Containerisation**: Docker + Docker Compose

## 📋 Prérequis

- Docker
- Docker Compose

## 🚀 Démarrage

1. **Cloner ou naviguer dans le répertoire du projet**
   ```bash
   cd /Users/princedioufy/DEV/test-load-balancer
   ```

2. **Construire et démarrer les containers**
   ```bash
   docker-compose up --build
   ```

3. **Attendre que tous les services soient démarrés**
   Vous devriez voir les logs des 6 containers (3 load balancers + 3 backends)

   Attendez de voir :
   ```
   backend1 | Starting WebSocket server on port 8765...
   backend1 | Starting Streamlit on port 8501...
   backend1 | You can now view your Streamlit app in your browser.
   ```

## 🧪 Tests des Méthodes de Load Balancing

### ⚠️ Test 1 : Round Robin - SANS Sticky Session (Port 8082)

**C'est ici que vous verrez le PROBLÈME avec Round Robin et les WebSockets !**

1. **Ouvrir dans le navigateur**
   ```
   http://localhost:8082
   ```

2. **Observer le comportement**
   - La **page HTTP** change de backend à chaque refresh (couleur rouge → bleu → vert → rouge...)
   - Le **WebSocket** va se **déconnecter/reconnecter** constamment
   - Vous verrez dans l'historique des messages : "❌ Connexion fermée" puis "🔄 Reconnexion"
   - Les compteurs WebSocket vont s'afficher puis disparaître
   - **Le WebSocket ne reste PAS stable** car nginx route vers un backend différent à chaque fois

3. **Pourquoi ça ne marche pas ?**
   - HTTP fonctionne sans problème (chaque requête est indépendante)
   - Mais WebSocket nécessite une connexion **persistante**
   - Round Robin change de backend à chaque requête
   - Résultat : le WebSocket se connecte à un backend, puis nginx route la connexion vers un autre → connexion perdue !

### ✅ Test 2 : IP Hash - Sticky Session par IP (Port 8080)

1. **Ouvrir dans le navigateur**
   ```
   http://localhost:8080
   ```

2. **Observer le comportement**
   - La page reste sur le **même backend** (même couleur)
   - Le **WebSocket se connecte et reste stable** (pastille verte)
   - Les 3 compteurs s'affichent et s'incrémentent en temps réel :
     - **Connexions Actives** : nombre de clients WebSocket connectés
     - **Compteur Auto** : s'incrémente automatiquement chaque seconde
     - **Messages Reçus** : nombre total de messages traités
   - Le badge "Backend WS: backendX" montre que vous êtes toujours sur le même backend

3. **Test avec curl**
   ```bash
   # Toutes les requêtes vont au même backend
   for i in {1..10}; do
     curl -s http://localhost:8080 | grep -o "backend[0-9]"
   done
   ```

### ✅ Test 3 : Cookie-based - Sticky Session par Cookie (Port 8081)

1. **Ouvrir dans le navigateur**
   ```
   http://localhost:8081
   ```

2. **Observer le comportement**
   - Même comportement stable que IP Hash
   - WebSocket fonctionne parfaitement
   - Les compteurs en temps réel fonctionnent

3. **Test sans cookies (mode navigation privée)**
   - Ouvrir plusieurs fenêtres en navigation privée
   - Chaque fenêtre peut aller vers un backend différent
   - Mais dans chaque fenêtre, la connexion reste stable

## 🔌 Fonctionnalités WebSocket

### Ce que vous voyez en temps réel :

1. **Indicateur de connexion**
   - 🟢 Vert = Connecté
   - 🔴 Rouge = Déconnecté
   - 🟠 Orange = Connexion en cours

2. **3 Compteurs en temps réel** (mis à jour chaque seconde)
   - **Connexions Actives** : Nombre de clients WebSocket connectés à CE backend
   - **Compteur Auto** : Incrémente automatiquement pour montrer que la connexion est vivante
   - **Messages Reçus** : Total de messages WebSocket reçus par ce backend

3. **Bouton "Envoyer Ping"**
   - Envoie un message ping au serveur WebSocket
   - Le serveur répond avec un pong
   - Vous voyez l'échange dans l'historique

4. **Historique des messages**
   - Tous les messages WebSocket avec timestamps
   - Messages système (connexion, déconnexion, erreurs)
   - Messages envoyés/reçus (ping/pong)

## 🎨 Interface Streamlit

Chaque backend affiche :

### 🖥️ Informations Container
- **Hostname** : Nom du container
- **IP du Container** : Adresse IP interne

### 📊 Statistiques
- **Requêtes HTTP traitées** : Compteur de requêtes HTTP (différent du compteur WebSocket)
- **Backend Name** : backend1, backend2, ou backend3

### 🍪 Cookies & Headers
- Informations sur les requêtes HTTP

### 🔌 WebSocket (section temps réel)
- Tout ce qui est décrit ci-dessus

## 🧪 Scénarios de Test Avancés

### 1. Comparer les 3 méthodes côte à côte

```bash
# Ouvrir 3 onglets dans le navigateur :
# http://localhost:8082 (Round Robin - WebSocket cassé ❌)
# http://localhost:8080 (IP Hash - WebSocket stable ✅)
# http://localhost:8081 (Cookie - WebSocket stable ✅)

# Rafraîchir les 3 en même temps (Cmd+R ou F5) et observer la différence !
```

**Résultat attendu** :
- Port 8082 : WebSocket se déconnecte/reconn ecte, couleur de page change
- Port 8080 : WebSocket stable, même couleur
- Port 8081 : WebSocket stable, même couleur

### 2. Test de charge HTTP

```bash
# Avec Round Robin - distribution équitable
echo "=== ROUND ROBIN (Port 8082) ==="
for i in {1..12}; do
  echo -n "Request $i: "
  curl -s http://localhost:8082 | grep -o "backend[0-9]"
done

# Avec IP Hash - toujours le même
echo "=== IP HASH (Port 8080) ==="
for i in {1..12}; do
  echo -n "Request $i: "
  curl -s http://localhost:8080 | grep -o "backend[0-9]"
done
```

### 3. Simuler plusieurs clients WebSocket

```bash
# Terminal 1 : Ouvrir le port 8080 dans le navigateur
# Terminal 2 : Ouvrir le port 8080 dans un autre navigateur ou en navigation privée

# Regarder le compteur "Connexions Actives" augmenter !
# Chaque client se connecte au même backend (grâce à IP hash)
```

### 4. Tester la résilience

```bash
# Dans un terminal, arrêter un backend
docker-compose stop backend2

# Dans le navigateur sur port 8080 ou 8081 :
# - Si vous étiez sur backend2 : connexion perdue, puis reconnexion vers backend1 ou backend3
# - Si vous étiez sur backend1 ou backend3 : aucun impact

# Redémarrer backend2
docker-compose start backend2
```

## 📝 Notes sur les Méthodes de Load Balancing

### Round Robin (par défaut)
**Avantages :**
- Distribution parfaitement équitable de la charge HTTP
- Simple et prévisible
- Pas de dépendance à l'IP ou aux cookies
- Idéal pour des applications stateless (API REST pures)

**Inconvénients :**
- ❌ **CASSE les WebSockets** - connexion persistante impossible
- ❌ Problématique pour les sessions utilisateur
- ❌ Non adapté pour les applications avec état
- ❌ Vous le verrez clairement sur le port 8082 !

### IP Hash (`ip_hash`)
**Avantages :**
- ✅ Maintient les WebSockets stables
- ✅ Simple à configurer
- ✅ Pas besoin de cookies
- ✅ Fonctionne avec tous les types de clients

**Inconvénients :**
- Problème avec les clients derrière NAT/proxy (plusieurs utilisateurs = même IP)
- Distribution peut être inégale
- Change si l'IP du client change (changement de réseau)

### Cookie-based (`hash $cookie_backend_id`)
**Avantages :**
- ✅ Maintient les WebSockets stables
- ✅ Plus fiable que IP hash
- ✅ Fonctionne avec NAT/proxies
- ✅ Meilleure distribution
- ✅ **Méthode recommandée en production**

**Inconvénients :**
- Nécessite que le client accepte les cookies
- Peut être effacé par l'utilisateur
- Légèrement plus complexe à configurer

## 🔍 Vérification des Logs

```bash
# Voir tous les logs
docker-compose logs -f

# Logs d'un backend spécifique
docker-compose logs -f backend1

# Voir les connexions WebSocket
docker-compose logs backend1 backend2 backend3 | grep "WebSocket"

# Voir les compteurs
docker-compose logs backend1 | grep "counters"
```

## 🛠️ Commandes Utiles

```bash
# Redémarrer les services
docker-compose restart

# Arrêter les services
docker-compose down

# Reconstruire les images
docker-compose build --no-cache

# Voir les containers actifs
docker-compose ps

# Accéder au shell d'un container
docker-compose exec backend1 sh

# Voir les stats nginx
curl http://localhost:8082/nginx-status
curl http://localhost:8080/nginx-status
curl http://localhost:8081/nginx-status
```

## 🧹 Nettoyage

```bash
# Arrêter et supprimer tous les containers, réseaux et volumes
docker-compose down -v

# Supprimer également les images
docker-compose down -v --rmi all
```

## 🐛 Dépannage

### Les backends ne démarrent pas
```bash
# Vérifier les logs
docker-compose logs backend1

# Reconstruire les images
docker-compose build --no-cache backend1
```

### Streamlit ne s'affiche pas
```bash
# Vérifier que le container est bien démarré
docker-compose ps

# Vérifier les logs Streamlit
docker-compose logs backend1 | grep Streamlit

# Tester directement le backend (sans load balancer)
# Modifier docker-compose.yml pour exposer le port 8501 de backend1
# Puis accéder à http://localhost:8501
```

### Les WebSockets ne fonctionnent pas
```bash
# Vérifier que le serveur WebSocket est démarré
docker-compose logs backend1 | grep "WebSocket server"

# Vérifier la configuration nginx
docker-compose exec nginx-lb-iphash cat /etc/nginx/nginx.conf

# Tester avec wscat (si installé)
npm install -g wscat
wscat -c ws://localhost:8080/ws
```

### Ports déjà utilisés
Si les ports 8080, 8081 ou 8082 sont déjà utilisés, modifiez-les dans `docker-compose.yml`:
```yaml
ports:
  - "9080:80"  # Changer 8080 en 9080 par exemple
```

## 📚 Ressources

- [Nginx Load Balancing](https://nginx.org/en/docs/http/load_balancing.html)
- [Nginx WebSocket Proxying](https://nginx.org/en/docs/http/websocket.html)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Python websockets](https://websockets.readthedocs.io/)

## ✅ Validation

Votre setup fonctionne correctement si :

1. ✅ Les 6 containers démarrent sans erreur
2. ✅ `http://localhost:8082` affiche une page Streamlit colorée
3. ✅ `http://localhost:8080` affiche une page Streamlit colorée
4. ✅ `http://localhost:8081` affiche une page Streamlit colorée
5. ✅ **Sur le port 8082** : la couleur change à chaque refresh ET le WebSocket se déconnecte/reconnecte
6. ✅ **Sur le port 8080** : la couleur reste la même ET le WebSocket reste connecté (pastille verte)
7. ✅ **Sur le port 8081** : la couleur reste la même ET le WebSocket reste connecté (pastille verte)
8. ✅ Les 3 compteurs WebSocket s'incrémentent en temps réel
9. ✅ Le bouton "Envoyer Ping" fonctionne et affiche un pong dans l'historique
10. ✅ Le badge "Backend WS: backendX" affiche le bon backend

## 🎯 Conclusion

Ce projet démontre clairement que :
- **Round Robin ne convient PAS aux applications avec WebSockets ou sessions**
- **IP Hash et Cookie-based permettent les connexions persistantes (WebSockets)**
- **Cookie-based est généralement le meilleur choix en production**

Amusez-vous bien avec les tests ! 🚀
