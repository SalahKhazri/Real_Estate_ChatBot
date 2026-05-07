import React from 'react';
import ChatBot from './components/ChatBot';
import { Home, Search, Building2, Phone } from 'lucide-react';

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Building2 className="text-blue-600" size={28} />
            <h1 className="text-xl font-bold text-gray-900">Immobilier Pro</h1>
          </div>
          <nav className="hidden md:flex gap-6 text-sm text-gray-600">
            <a href="#" className="hover:text-blue-600 transition-colors">Accueil</a>
            <a href="#" className="hover:text-blue-600 transition-colors">Nos biens</a>
            <a href="#" className="hover:text-blue-600 transition-colors">Services</a>
            <a href="#" className="hover:text-blue-600 transition-colors">Contact</a>
          </nav>
          <button className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-700 transition-colors">
            Estimation gratuite
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
            Trouvez votre <span className="text-blue-600">bien idéal</span>
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Notre assistant IA vous aide à trouver le bien parfait parmi notre sélection exclusive. 
            Posez-lui vos questions en toute simplicité !
          </p>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-6 mb-16">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <div className="bg-blue-100 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
              <Search className="text-blue-600" size={24} />
            </div>
            <h3 className="font-bold text-gray-900 mb-2">Recherche intelligente</h3>
            <p className="text-sm text-gray-600">Décrivez votre projet en langage naturel, notre IA trouve les biens correspondants.</p>
          </div>
          
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <div className="bg-green-100 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
              <Home className="text-green-600" size={24} />
            </div>
            <h3 className="font-bold text-gray-900 mb-2">Biens vérifiés</h3>
            <p className="text-sm text-gray-600">Tous nos biens sont visités et vérifiés par nos agents experts.</p>
          </div>
          
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <div className="bg-purple-100 w-12 h-12 rounded-lg flex items-center justify-center mb-4">
              <Phone className="text-purple-600" size={24} />
            </div>
            <h3 className="font-bold text-gray-900 mb-2">Accompagnement 24/7</h3>
            <p className="text-sm text-gray-600">Notre chatbot est disponible à tout moment pour répondre à vos questions.</p>
          </div>
        </div>

        {/* CTA */}
        <div className="bg-blue-600 rounded-2xl p-8 text-center text-white">
          <h3 className="text-2xl font-bold mb-2">Prêt à trouver votre nouveau chez-vous ?</h3>
          <p className="text-blue-100 mb-6">Cliquez sur le bouton de chat en bas à droite pour commencer !</p>
          <div className="inline-flex items-center gap-2 bg-white text-blue-600 px-6 py-3 rounded-xl font-semibold">
            <span>💬 Ouvrir le chat</span>
          </div>
        </div>
      </main>

      {/* ChatBot */}
      <ChatBot />
    </div>
  );
}

export default App;