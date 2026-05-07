import os
import json
import re
from typing import List, Dict, Any, Optional
import httpx
from .data_service import data_service

class AIService:
    def __init__(self):
        self.use_local = os.getenv('USE_LOCAL_AI', 'false').lower() == 'true'
        self.openrouter_key = os.getenv('OPENROUTER_API_KEY', '')
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.conversation_contexts = {}  # Stockage simple en mémoire
    
    def _extract_filters(self, message: str) -> Dict[str, Any]:
        """Extraction intelligente des filtres depuis le message utilisateur"""
        message_lower = message.lower()
        filters = {}
        
        # Extraction ville
        villes = ['paris', 'lyon', 'marseille', 'bordeaux', 'nice', 'toulouse', 'nantes']
        for ville in villes:
            if ville in message_lower:
                filters['ville'] = ville.capitalize()
        
        # Type de bien
        types = {
            'appartement': 'appartement',
            'maison': 'maison',
            'villa': 'villa',
            'loft': 'loft',
            'studio': 'appartement'
        }
        for type_key, type_val in types.items():
            if type_key in message_lower:
                filters['type_bien'] = type_val
        
        # Transaction
        if any(word in message_lower for word in ['louer', 'location', 'loyer']):
            filters['transaction'] = 'location'
        elif any(word in message_lower for word in ['acheter', 'vente', 'achete', 'prix']):
            filters['transaction'] = 'vente'
        
        # Budget / Prix
        prix_patterns = [
            r'(\d+)\s*000\s*€',  # 450 000 €
            r'(\d+)\s*k€',       # 450k€
            r'(\d+)\s*euros',    # 450000 euros
            r'moins\s+de\s+(\d+)', # moins de 500
            r'(\d+)\s*000\s*euros' # 450 000 euros
        ]
        
        for pattern in prix_patterns:
            match = re.search(pattern, message_lower)
            if match:
                prix = int(match.group(1))
                if prix < 100:  # C'est en milliers
                    prix = prix * 1000
                if 'moins' in message_lower or 'maximum' in message_lower or 'max' in message_lower:
                    filters['prix_max'] = prix
                elif 'plus' in message_lower or 'minimum' in message_lower or 'min' in message_lower:
                    filters['prix_min'] = prix
                else:
                    filters['prix_max'] = int(prix * 1.3)  # +/- 30%
                    filters['prix_min'] = int(prix * 0.7)
                break
        
        # Surface
        surface_match = re.search(r'(\d+)\s*m²', message_lower)
        if surface_match:
            filters['surface_min'] = int(surface_match.group(1))
        
        # Chambres
        chambre_patterns = [
            r'(\d+)\s*chambre',
            r'(\d+)\s*pièces',
            r'(\d+)\s*pieces'
        ]
        for pattern in chambre_patterns:
            match = re.search(pattern, message_lower)
            if match:
                filters['chambres_min'] = int(match.group(1))
                break
        
        return filters
    
    def _build_context(self, message: str, filters: Dict[str, Any]) -> str:
        """Construit le contexte RAG pour l'IA"""
        context_parts = []
        
        # Info agence
        agence = data_service.get_agence_info()
        context_parts.append(f"AGENCE: {agence['nom']} - {agence['adresse']} - Tel: {agence['telephone']}")
        
        # Biens filtrés ou recherche sémantique
        if filters:
            properties = data_service.filter_properties(**filters)
        else:
            properties = data_service.semantic_search(message, top_k=3)
        
        if properties:
            context_parts.append("\nBIENS DISPONIBLES:")
            for i, prop in enumerate(properties[:5], 1):
                context_parts.append(f"""
{i}. {prop['titre']} ({prop['id']})
   - Type: {prop['type']} | Transaction: {prop['transaction']}
   - Prix: {prop['prix']:,}€ | Surface: {prop['surface']}m²
   - {prop['pieces']} pièces, {prop['chambres']} chambres
   - Localisation: {prop['ville']}, {prop['quartier']}
   - DPE: {prop['dpe']} | Année: {prop['annee_construction']}
   - Caractéristiques: {', '.join(prop['caracteristiques'])}
   - Description: {prop['description']}
""")
        
        # FAQ
        faq = data_service.get_faq()
        if faq:
            context_parts.append("\nFAQ CONNUE:")
            for item in faq:
                context_parts.append(f"Q: {item['question']}\nR: {item['reponse']}")
        
        # Services
        services = data_service.data.get('services', [])
        context_parts.append(f"\nSERVICES: {', '.join(services)}")
        
        return "\n".join(context_parts)
    
    async def _call_openrouter(self, messages: List[Dict[str, str]]) -> str:
        """Appel API OpenRouter (gratuit avec limites généreuses)"""
        headers = {
            "Authorization": f"Bearer {self.openrouter_key}",
            "HTTP-Referer": "https://immobilier-chatbot.local",
            "X-Title": "Real Estate Chatbot"
        }
        
        payload = {
            "model": "mistralai/mistral-7b-instruct:free",  # Modèle gratuit
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.api_url,
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['message']['content']
    
    async def _call_local_ai(self, messages: List[Dict[str, str]]) -> str:
        """Alternative: Ollama en local (100% gratuit)"""
        # Format pour Ollama
        prompt = ""
        for msg in messages:
            if msg['role'] == 'system':
                prompt += f"System: {msg['content']}\n"
            elif msg['role'] == 'user':
                prompt += f"User: {msg['content']}\n"
            else:
                prompt += f"Assistant: {msg['content']}\n"
        prompt += "Assistant: "
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "mistral",  # ou "llama2", "codellama"
                    "prompt": prompt,
                    "stream": False
                }
            )
            response.raise_for_status()
            return response.json()['response']
    
    async def generate_response(self, 
                               message: str, 
                               conversation_history: List[Dict[str, Any]],
                               session_id: str = "default") -> Dict[str, Any]:
        """Génère une réponse IA avec RAG"""
        
        # Extraction des filtres
        filters = self._extract_filters(message)
        
        # Construction du contexte
        context = self._build_context(message, filters)
        
        # Récupération des biens trouvés
        if filters:
            found_properties = data_service.filter_properties(**filters)
        else:
            found_properties = data_service.semantic_search(message, top_k=3)
        
        # Construction du prompt système
        system_prompt = f"""Tu es un assistant virtuel expert en immobilier pour l'agence {data_service.get_agence_info()['nom']}. 
Tu aides les clients à trouver leur bien idéal, réponds à leurs questions et les oriente vers les meilleures options.

RÈGLES IMPORTANTES:
- Réponds UNIQUEMENT en te basant sur les données fournies ci-dessous
- Si tu ne trouves pas de bien correspondant, propose des alternatives
- Sois chaleureux, professionnel et concis
- Mentionne toujours le prix et la localisation quand tu parles d'un bien
- Pour les visites, redirige vers le téléphone ou l'email de l'agence
- Ne invente JAMAIS d'informations qui ne sont pas dans les données
- Réponds en français

DONNÉES CONTEXTUELLES:
{context}
"""
        
        # Construction des messages
        messages = [{"role": "system", "content": system_prompt}]
        
        # Ajout de l'historique (limité aux 5 derniers messages)
        for hist_msg in conversation_history[-5:]:
            messages.append({
                "role": hist_msg['role'],
                "content": hist_msg['content']
            })
        
        messages.append({"role": "user", "content": message})
        
        # Appel IA
        try:
            if self.use_local:
                ai_response = await self._call_local_ai(messages)
            else:
                ai_response = await self._call_openrouter(messages)
        except Exception as e:
            # Fallback: réponse basée sur les données uniquement
            ai_response = self._generate_fallback_response(message, found_properties, filters)
        
        return {
            "response": ai_response,
            "properties_found": found_properties[:5],
            "suggested_filters": filters if filters else None,
            "session_id": session_id
        }
    
    def _generate_fallback_response(self, message: str, properties: List[Dict], filters: Dict) -> str:
        """Réponse de secours si l'API IA échoue"""
        if not properties:
            return """Je n'ai pas trouvé de bien correspondant exactement à votre recherche. 
Pouvez-vous me donner plus de détails ? (budget, surface, ville souhaitée...)"""
        
        response = "Voici les biens qui correspondent à votre recherche :\n\n"
        for prop in properties[:3]:
            response += f"🏠 **{prop['titre']}**\n"
            response += f"   💰 {prop['prix']:,}€ | 📐 {prop['surface']}m² | 📍 {prop['ville']}\n"
            response += f"   {prop['description'][:100]}...\n\n"
        
        response += "Souhaitez-vous plus d'informations sur l'un de ces biens ou planifier une visite ?"
        return response

ai_service = AIService()