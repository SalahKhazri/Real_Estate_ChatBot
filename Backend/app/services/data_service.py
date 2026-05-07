import json
import os
from typing import List, Dict, Any, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class DataService:
    def __init__(self):
        self.data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'properties.json')
        self.data = self._load_data()
        self.vectorizer = None
        self.tfidf_matrix = None
        self._build_search_index()
    
    def _load_data(self) -> Dict[str, Any]:
        with open(self.data_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _build_search_index(self):
        """Index TF-IDF pour la recherche sémantique"""
        texts = []
        for prop in self.data['biens']:
            text = f"{prop['titre']} {prop['description']} {prop['ville']} {prop['quartier']} "
            text += f"{prop['type']} {' '.join(prop['caracteristiques'])}"
            texts.append(text)
        
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words='english',  # Vous pouvez ajouter des stop words français
            ngram_range=(1, 2),
            max_features=1000
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(texts)
        self.properties_list = self.data['biens']
    
    def get_all_properties(self) -> List[Dict[str, Any]]:
        return self.data['biens']
    
    def get_agence_info(self) -> Dict[str, str]:
        return self.data['agence']
    
    def get_faq(self) -> List[Dict[str, str]]:
        return self.data.get('faq', [])
    
    def filter_properties(self, 
                         ville: Optional[str] = None,
                         type_bien: Optional[str] = None,
                         transaction: Optional[str] = None,
                         prix_min: Optional[float] = None,
                         prix_max: Optional[float] = None,
                         surface_min: Optional[float] = None,
                         chambres_min: Optional[int] = None) -> List[Dict[str, Any]]:
        results = self.data['biens'].copy()
        
        if ville:
            results = [p for p in results if ville.lower() in p['ville'].lower()]
        if type_bien:
            results = [p for p in results if type_bien.lower() in p['type'].lower()]
        if transaction:
            results = [p for p in results if p['transaction'].lower() == transaction.lower()]
        if prix_min is not None:
            results = [p for p in results if p['prix'] >= prix_min]
        if prix_max is not None:
            results = [p for p in results if p['prix'] <= prix_max]
        if surface_min is not None:
            results = [p for p in results if p['surface'] >= surface_min]
        if chambres_min is not None:
            results = [p for p in results if p['chambres'] >= chambres_min]
        
        return results
    
    def semantic_search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Recherche sémantique avec TF-IDF"""
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.05:  # Seuil de pertinence
                prop = self.properties_list[idx].copy()
                prop['score'] = float(similarities[idx])
                results.append(prop)
        
        return results
    
    def get_property_by_id(self, prop_id: str) -> Optional[Dict[str, Any]]:
        for prop in self.data['biens']:
            if prop['id'] == prop_id:
                return prop
        return None
    
    def get_price_stats(self) -> Dict[str, Any]:
        """Statistiques de prix par ville"""
        stats = {}
        for prop in self.data['biens']:
            ville = prop['ville']
            if ville not in stats:
                stats[ville] = []
            stats[ville].append(prop['prix_m2'])
        
        return {ville: {
            'moyenne': round(np.mean(prices), 2),
            'min': round(np.min(prices), 2),
            'max': round(np.max(prices), 2)
        } for ville, prices in stats.items()}

data_service = DataService()