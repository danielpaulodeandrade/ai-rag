import React, { useState } from 'react';
import axios from 'axios';
import { Save, X, User, CheckCircle, Loader2 } from 'lucide-react';

export default function SaveKnowledgeModal({
  isOpen,
  onClose,
  contentToSave,
  originalQuestion,
}) {
  const [authorName, setAuthorName] = useState('');
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSave = async () => {
    if (!authorName.trim()) {
      alert('Por favor, digite seu nome para assinar este conhecimento.');
      return;
    }

    setLoading(true);
    try {
      await axios.post('http://localhost:8000/rag/save-knowledge', {
        author: authorName,
        content: contentToSave,
        original_question: originalQuestion,
      });
      alert(
        `✅ Sucesso! O conhecimento foi salvo na pasta 'md-gerados' e o sistema está re-aprendendo.`
      );
      setAuthorName(''); // Limpa nome
      onClose();
    } catch (error) {
      console.error(error);
      alert('Erro ao salvar conhecimento.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[60]">
      <div className="bg-white p-6 rounded-2xl w-full max-w-md shadow-2xl border border-gray-100 animate-in fade-in zoom-in-95 duration-200">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-lg font-bold flex items-center gap-2 text-gray-800">
            <Save className="w-5 h-5 text-green-600" /> Oficializar Conhecimento
          </h2>
          <button onClick={onClose}>
            <X className="w-5 h-5 text-gray-400 hover:text-red-500" />
          </button>
        </div>

        <div className="space-y-4">
          <p className="text-sm text-gray-600">
            Você está prestes a salvar esta resposta como{' '}
            <strong>Verdade Oficial</strong>. Isso ajudará o RAG a responder
            corretamente no futuro.
          </p>

          <div className="bg-gray-50 p-3 rounded-lg border border-gray-200 text-xs text-gray-500 italic line-clamp-4">
            "{contentToSave}"
          </div>

          <div>
            <label className="text-sm font-bold text-gray-700 block mb-1">
              Responsável (Seu Nome)
            </label>
            <div className="flex gap-2 items-center border rounded-lg p-2 focus-within:ring-2 ring-green-500/20">
              <User className="w-4 h-4 text-gray-400" />
              <input
                autoFocus
                type="text"
                placeholder="Ex: João Silva - Eng. Software"
                value={authorName}
                onChange={(e) => setAuthorName(e.target.value)}
                className="flex-1 outline-none text-sm"
                onKeyDown={(e) => e.key === 'Enter' && handleSave()}
              />
            </div>
          </div>

          <button
            onClick={handleSave}
            disabled={loading}
            className="w-full bg-green-600 text-white p-3 rounded-xl font-bold hover:bg-green-700 transition-all flex justify-center gap-2 items-center"
          >
            {loading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <CheckCircle className="w-5 h-5" />
            )}
            {loading ? 'Salvando e Processando...' : 'Confirmar e Salvar'}
          </button>
        </div>
      </div>
    </div>
  );
}
