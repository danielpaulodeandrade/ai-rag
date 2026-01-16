import React, { useState, useEffect } from "react";
import axios from "axios";
import {
  Settings,
  Save,
  RefreshCw,
  X,
  Server,
  Brain,
  Database,
  Sliders,
  RotateCcw,
  Zap,
} from "lucide-react";

export default function SettingsModal({ isOpen, onClose }) {
  const [ollamaUrl, setOllamaUrl] = useState(
    import.meta.env.VITE_OLLAMA_HOST || "http://localhost:11434"
  );

  const [llmList, setLlmList] = useState([]);
  const [embedList, setEmbedList] = useState([]);

  const [selectedLLM, setSelectedLLM] = useState("");
  const [selectedEmbed, setSelectedEmbed] = useState("");

  const [temperature, setTemperature] = useState(0.1);
  const [numCtx, setNumCtx] = useState(4096);
  const [numGpu, setNumGpu] = useState(99);
  const [batchSize, setBatchSize] = useState(32);

  const [loading, setLoading] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);

  const applyLocalDefault = () => {
    const confirmReset = window.confirm(
      "Restaurar configuração otimizada para GTX 1050 Ti?"
    );
    if (!confirmReset) return;

    setOllamaUrl("http://localhost:11434");
    setTemperature(0.1);
    setNumCtx(2048);
    setNumGpu(99);
    setBatchSize(32);
    setSelectedLLM("qwen2.5-coder:1.5b");
    setSelectedEmbed("nomic-embed-text-v1.5");

    alert(
      "Configuração definida para GTX 1050 Ti.\n\nClique no botão de 'Refresh' se os modelos não aparecerem nas listas."
    );
  };

  const fetchModels = async () => {
    setLoading(true);
    setLlmList([]);
    setEmbedList([]);
    try {
      const res = await axios.get(
        `http://localhost:8000/system/models?url=${ollamaUrl}`
      );
      if (res.data.llms) setLlmList(res.data.llms);
      if (res.data.embeddings) setEmbedList(res.data.embeddings);
    } catch (error) {
      console.error("Erro", error);
      alert("Erro ao conectar no servidor Ollama.");
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      await axios.post("http://localhost:8000/system/config", {
        ollama_url: ollamaUrl,
        llm_model: selectedLLM,
        embedding_provider: "ollama",
        embedding_model: selectedEmbed,
        temperature: parseFloat(temperature),
        num_ctx: parseInt(numCtx),
        num_gpu: parseInt(numGpu),
        embedding_batch_size: parseInt(batchSize),
      });
      alert("✅ Configuração salva!");
      onClose();
    } catch (error) {
      alert("Erro ao salvar configuração.");
    }
  };

  const handleHotReload = async () => {
    setLoading(true);
    try {
      await axios.post("http://localhost:8000/system/reload");
      alert("⚡ Memória RAM recarregada! O sistema está atualizado.");
    } catch (error) {
      alert("Erro ao recarregar memória.");
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 backdrop-blur-md flex items-center justify-center z-50 p-4">
      <div
        className="bg-white bg-opacity-95 backdrop-blur-xl p-8 rounded-3xl w-full max-w-2xl shadow-2xl border border-gray-200 max-h-screen overflow-y-auto"
        style={{ maxHeight: "90vh" }}
      >
        <div className="flex justify-between items-center mb-8">
          <h2 className="text-2xl font-bold flex items-center gap-3 text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
            <div className="bg-gradient-to-br from-blue-500 to-purple-600 p-2.5 rounded-xl">
              <Settings className="w-6 h-6 text-white" />
            </div>
            Configuração do Sistema
          </h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-xl transition-all transform hover:rotate-90 duration-300"
          >
            <X className="w-6 h-6 text-gray-400" />
          </button>
        </div>

        {/* Botão Restaurar */}
        <div className="mb-8 space-y-3">
          <button
            onClick={applyLocalDefault}
            className="w-full flex items-center justify-center gap-3 bg-gradient-to-r from-green-50 to-emerald-50 text-green-700 border-2 border-green-200/50 p-4 rounded-2xl hover:shadow-lg hover:scale-[1.02] transition-all font-semibold group"
          >
            <RotateCcw className="w-5 h-5 group-hover:rotate-180 transition-transform duration-500" />
            Restaurar Padrão Local (GTX 1050 Ti)
          </button>

          {/* NOVO BOTÃO: HOT RELOAD */}
          <button
            onClick={handleHotReload}
            disabled={loading}
            className="w-full flex items-center justify-center gap-3 bg-gradient-to-r from-amber-50 to-orange-50 text-amber-700 border-2 border-amber-200/50 p-4 rounded-2xl hover:shadow-lg hover:scale-[1.02] transition-all font-semibold group"
          >
            <Zap
              className={`w-5 h-5 ${
                loading ? "animate-pulse" : "group-hover:text-amber-600"
              }`}
            />
            {loading
              ? "Recarregando..."
              : "Forçar Atualização da Memória (Hot Reload)"}
          </button>
        </div>

        {/* Ollama URL */}
        <div className="bg-gradient-to-br from-gray-50 to-blue-50 p-5 rounded-2xl border border-gray-300 mb-6 shadow-sm">
          <label className="text-xs font-bold text-gray-600 uppercase flex items-center gap-2 mb-3">
            <Server className="w-4 h-4 text-blue-600" />
            Ollama URL
          </label>
          <div className="flex gap-3">
            <input
              value={ollamaUrl}
              onChange={(e) => setOllamaUrl(e.target.value)}
              className="flex-1 p-3 border-2 border-gray-300 rounded-xl text-sm font-mono focus:border-blue-400 focus:ring-4 focus:ring-blue-200 transition-all bg-white focus:outline-none"
            />
            <button
              onClick={fetchModels}
              disabled={loading}
              className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white px-5 rounded-xl shadow-lg hover:shadow-xl transition-all transform hover:scale-105 disabled:opacity-50"
            >
              <RefreshCw
                className={`w-4 h-4 ${loading ? "animate-spin" : ""}`}
              />
            </button>
          </div>
        </div>

        {/* Seleção de Modelos */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-6">
          <div className="bg-white p-5 rounded-2xl border-2 border-gray-300 shadow-sm hover:shadow-md transition-shadow">
            <label className="text-sm font-bold text-gray-700 flex items-center gap-2 mb-3">
              <Brain className="w-5 h-5 text-purple-600" />
              LLM Model
            </label>
            <select
              value={selectedLLM}
              onChange={(e) => setSelectedLLM(e.target.value)}
              className="w-full p-3 border-2 border-gray-300 rounded-xl text-sm bg-white focus:border-purple-400 focus:ring-4 focus:ring-purple-200 transition-all cursor-pointer focus:outline-none"
            >
              <option value="">{selectedLLM || "Selecione o modelo..."}</option>
              {llmList.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>

          <div className="bg-white p-5 rounded-2xl border-2 border-gray-300 shadow-sm hover:shadow-md transition-shadow">
            <label className="text-sm font-bold text-gray-700 flex items-center gap-2 mb-3">
              <Database className="w-5 h-5 text-blue-600" />
              Embedding Model
            </label>
            <select
              value={selectedEmbed}
              onChange={(e) => setSelectedEmbed(e.target.value)}
              className="w-full p-3 border-2 border-gray-300 rounded-xl text-sm bg-white focus:border-blue-400 focus:ring-4 focus:ring-blue-200 transition-all cursor-pointer focus:outline-none"
            >
              <option value="">
                {selectedEmbed || "Selecione o modelo..."}
              </option>
              {embedList.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Parâmetros Avançados */}
        <div className="border-t-2 border-gray-300 pt-6">
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="flex items-center gap-3 text-sm font-bold text-gray-700 hover:text-blue-600 transition-colors w-full mb-4"
          >
            <Sliders
              className={`w-5 h-5 transition-transform ${
                showAdvanced ? "rotate-180" : ""
              }`}
            />
            Parâmetros Avançados
            <span className="ml-auto text-xs bg-blue-100 text-blue-600 px-3 py-1 rounded-full">
              {showAdvanced ? "Ocultar" : "Mostrar"}
            </span>
          </button>

          {showAdvanced && (
            <div className="space-y-5 bg-gradient-to-br from-gray-50 to-purple-50 p-6 rounded-2xl border border-gray-300">
              <div>
                <label className="text-xs font-bold text-gray-600 flex justify-between mb-3">
                  Temperatura
                  <span className="text-blue-600 bg-blue-100 px-3 py-0.5 rounded-full">
                    {temperature}
                  </span>
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={temperature}
                  onChange={(e) => setTemperature(e.target.value)}
                  className="w-full h-3 rounded-full cursor-pointer"
                  style={{
                    background: `linear-gradient(to right, #93c5fd 0%, #c4b5fd 100%)`,
                  }}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-bold text-gray-600 block mb-2">
                    Contexto
                  </label>
                  <input
                    type="number"
                    value={numCtx}
                    onChange={(e) => setNumCtx(e.target.value)}
                    className="w-full p-3 border-2 border-gray-300 rounded-xl text-sm focus:border-blue-400 focus:ring-4 focus:ring-blue-200 transition-all focus:outline-none"
                  />
                  <p className="text-xs text-amber-600 mt-2 flex items-center gap-1">
                    <span className="w-1.5 h-1.5 bg-amber-500 rounded-full"></span>
                    1050 Ti: Máx 2048
                  </p>
                </div>

                <div>
                  <label className="text-xs font-bold text-gray-600 block mb-2">
                    GPU Layers
                  </label>
                  <input
                    type="number"
                    value={numGpu}
                    onChange={(e) => setNumGpu(e.target.value)}
                    className="w-full p-3 border-2 border-gray-300 rounded-xl text-sm focus:border-blue-400 focus:ring-4 focus:ring-blue-200 transition-all focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="text-xs font-bold text-gray-600 block mb-2">
                  Batch Size
                </label>
                <input
                  type="number"
                  value={batchSize}
                  onChange={(e) => setBatchSize(e.target.value)}
                  className="w-full p-3 border-2 border-gray-300 rounded-xl text-sm focus:border-blue-400 focus:ring-4 focus:ring-blue-200 transition-all focus:outline-none"
                />
              </div>
            </div>
          )}
        </div>

        {/* Botão Salvar */}
        <button
          onClick={handleSave}
          className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white p-4 rounded-2xl font-bold transition-all flex justify-center gap-3 mt-6 shadow-lg hover:shadow-xl transform hover:scale-105"
        >
          <Save className="w-5 h-5" />
          Salvar Configuração
        </button>
      </div>
    </div>
  );
}
