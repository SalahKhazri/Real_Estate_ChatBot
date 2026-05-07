import React, { useState, useRef, useEffect } from 'react';
import { 
  Send, 
  Bot, 
  User, 
  Home, 
  MapPin, 
  Euro, 
  Maximize, 
  Bed, 
  X,
  MessageCircle,
  ChevronRight,
  Phone,
  Mail,
  Clock
} from 'lucide-react';
import { sendMessage, getAgenceInfo } from '../services/api';

const PropertyCard = ({ property }) => {
  return (
    <div className="property-card mb-3">
      <div className="p-4">
        <div className="flex justify-between items-start mb-2">
          <h4 className="font-bold text-gray-900 text-sm">{property.titre}</h4>
          <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
            {property.transaction === 'vente' ? 'À vendre' : 'À louer'}
          </span>
        </div>
        
        <div className="grid grid-cols-2 gap-2 text-xs text-gray-600 mb-2">
          <div className="flex items-center gap-1">
            <Euro size={14} className="text-green-600" />
            <span className="font-semibold text-green-700">{property.prix.toLocaleString()}€</span>
          </div>
          <div className="flex items-center gap-1">
            <Maximize size={14} />
            <span>{property.surface}m²</span>
          </div>
          <div className="flex items-center gap-1">
            <MapPin size={14} className="text-red-500" />
            <span>{property.ville}, {property.quartier}</span>
          </div>
          <div className="flex items-center gap-1">
            <Bed size={14} />
            <span>{property.chambres} ch.</span>
          </div>
        </div>
        
        <p className="text-xs text-gray-500 line-clamp-2 mb-2">{property.description}</p>
        
        <div className="flex flex-wrap gap-1 mb-3">
          {property.caracteristiques.slice(0, 3).map((carac, idx) => (
            <span key={idx} className="bg-gray-100 text-gray-600 text-xs px-2 py-0.5 rounded">
              {carac.replace('_', ' ')}
            </span>
          ))}
        </div>
        
        <button className="w-full bg-blue-600 hover:bg-blue-700 text-white text-xs py-2 rounded-lg transition-colors flex items-center justify-center gap-1">
          Voir le détail <ChevronRight size={14} />
        </button>
      </div>
    </div>
  );
};

const ChatBot = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Bonjour ! 👋 Je suis votre assistant immobilier. Je peux vous aider à trouver le bien de vos rêves. Que recherchez-vous ? (appartement, maison, budget, ville...)',
      properties: []
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState(`session_${Date.now()}`);
  const [agenceInfo, setAgenceInfo] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  useEffect(() => {
    // Charger les infos de l'agence
    getAgenceInfo().then(info => setAgenceInfo(info)).catch(() => {});
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSend = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');
    setIsLoading(true);

    // Ajouter le message utilisateur
    const newMessages = [...messages, { role: 'user', content: userMessage, properties: [] }];
    setMessages(newMessages);

    try {
      const history = newMessages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      const response = await sendMessage(userMessage, history, sessionId);

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.response,
        properties: response.properties_found || []
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Désolé, une erreur est survenue. Veuillez réessayer ou contacter directement notre agence.',
        properties: [],
        isError: true
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const quickReplies = [
    "Appartement à Paris",
    "Maison avec jardin",
    "Budget max 500 000€",
    "Studio à louer"
  ];

  const handleQuickReply = (text) => {
    setInputMessage(text);
    // Optionnel: envoyer directement
    // setTimeout(() => handleSend(), 100);
  };

  return (
    <>
      {/* Bouton flottant */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-6 right-6 bg-blue-600 hover:bg-blue-700 text-white p-4 rounded-full shadow-lg transition-all hover:scale-110 z-50 flex items-center gap-2"
        >
          <MessageCircle size={24} />
          <span className="hidden sm:inline font-medium">Discuter</span>
        </button>
      )}

      {/* Fenêtre de chat */}
      {isOpen && (
        <div className="fixed bottom-6 right-6 w-[380px] h-[600px] bg-white rounded-2xl shadow-2xl flex flex-col overflow-hidden z-50 border border-gray-200">
          {/* Header */}
          <div className="bg-blue-600 text-white p-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="bg-white/20 p-2 rounded-full">
                <Bot size={20} />
              </div>
              <div>
                <h3 className="font-bold text-sm">Assistant Immobilier</h3>
                <div className="flex items-center gap-1 text-xs text-blue-100">
                  <span className="w-2 h-2 bg-green-400 rounded-full"></span>
                  En ligne
                </div>
              </div>
            </div>
            <button 
              onClick={() => setIsOpen(false)}
              className="hover:bg-white/20 p-1 rounded transition-colors"
            >
              <X size={20} />
            </button>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
            {messages.map((msg, index) => (
              <div key={index} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className="flex items-start gap-2 max-w-[90%]">
                  {msg.role === 'assistant' && (
                    <div className="bg-blue-100 p-1.5 rounded-full mt-1 flex-shrink-0">
                      <Bot size={16} className="text-blue-600" />
                    </div>
                  )}
                  
                  <div className="flex-1">
                    <div className={`chat-message ${msg.role} ${msg.isError ? 'bg-red-50 border-red-200 text-red-700' : ''}`}>
                      <div className="whitespace-pre-wrap">{msg.content}</div>
                    </div>
                    
                    {/* Cartes de propriétés */}
                    {msg.properties && msg.properties.length > 0 && (
                      <div className="mt-2">
                        {msg.properties.map((prop, pIdx) => (
                          <PropertyCard key={pIdx} property={prop} />
                        ))}
                      </div>
                    )}
                  </div>

                  {msg.role === 'user' && (
                    <div className="bg-gray-200 p-1.5 rounded-full mt-1 flex-shrink-0">
                      <User size={16} className="text-gray-600" />
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="flex justify-start">
                <div className="flex items-center gap-2 bg-white rounded-2xl px-4 py-3 shadow-md border border-gray-100">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                  </div>
                  <span className="text-xs text-gray-500">L'assistant réfléchit...</span>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Quick Replies */}
          {messages.length === 1 && (
            <div className="px-4 py-2 bg-gray-50 border-t border-gray-100">
              <p className="text-xs text-gray-500 mb-2">Suggestions rapides :</p>
              <div className="flex flex-wrap gap-2">
                {quickReplies.map((reply, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleQuickReply(reply)}
                    className="text-xs bg-white border border-gray-200 hover:border-blue-400 hover:text-blue-600 px-3 py-1.5 rounded-full transition-colors"
                  >
                    {reply}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Input */}
          <div className="p-4 bg-white border-t border-gray-200">
            <div className="flex gap-2">
              <input
                ref={inputRef}
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Écrivez votre message..."
                className="flex-1 bg-gray-100 border-0 rounded-xl px-4 py-3 text-sm focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all outline-none"
              />
              <button
                onClick={handleSend}
                disabled={!inputMessage.trim() || isLoading}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white p-3 rounded-xl transition-colors"
              >
                <Send size={18} />
              </button>
            </div>
          </div>

          {/* Footer info agence */}
          {agenceInfo && (
            <div className="bg-gray-50 px-4 py-2 border-t border-gray-200 text-xs text-gray-500 flex items-center justify-between">
              <span>{agenceInfo.nom}</span>
              <div className="flex gap-2">
                <Phone size={12} />
                <Mail size={12} />
              </div>
            </div>
          )}
        </div>
      )}
    </>
  );
};

export default ChatBot;