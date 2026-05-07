# 🏠 Real Estate Chatbot (React + FastAPI + Docker)

Ce projet est une application de chatbot immobilier utilisant :
- ⚛️ Frontend : React (Vite)
- 🚀 Backend : FastAPI
- 🐳 Docker : conteneurisation complète du projet

---

## 📁 Architecture du projet

```
real-estate-chatbot/
│
├── Frontend/ # React (Vite)
├── Backend/ # FastAPI
├── docker-compose.yml
└── README.md

```

---

## ⚙️ Prérequis

Avant de commencer, assure-toi d’avoir installé :

- Docker → https://www.docker.com/
- Docker Compose (inclus avec Docker Desktop)

---

## 🚀 Installation & exécution

### 1️⃣ Cloner le projet

```bash
git clone https://github.com/ton-compte/real-estate-chatbot.git
cd real-estate-chatbot

```

### 2️⃣ Lancer le projet avec Docker

```
docker compose up --build
```

### 3️⃣ Accéder aux services
- 🌐 Frontend (React) :

```
http://localhost:5173
```

- ⚡ Backend (FastAPI) :
```
http://localhost:8000
```

- 📚 Swagger API :
```
http://localhost:8000/docs
```

# 📦 Variables d’environnement

Créer un fichier .env dans Backend et Frontend si nécessaire.

### Exemple Backend:

```
OPENAI_API_KEY=your_key_here
```

# 🧠 Fonctionnalités
- Chatbot immobilier intelligent
- API FastAPI rapide et légère
- Interface React moderne
- Communication frontend ↔ backend via REST API
- Conteneurisation complète avec Docker
