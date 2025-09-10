"use client"

import React, { useState, useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { SettingsDialog } from "@/components/settings-dialog";
import { TraceView } from "@/components/trace-view";
import { ChevronDown } from "lucide-react";

// Define the structure for a message
interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: React.ReactNode;
  trace?: any[];
}

// Define the structure for settings
interface Settings {
  openai_api_key: string;
  gemini_api_key: string;
  model_provider: 'openai' | 'gemini';
  model_name: string;
}

const AssistantMessage = ({ msg }: { msg: Message }) => {
  const [showTrace, setShowTrace] = useState(false);

  return (
    <div className="flex justify-start">
      <div className="p-3 rounded-lg max-w-2xl bg-gray-200 dark:bg-gray-800">
        <div className="text-sm">{msg.content}</div>
        {msg.trace && (
          <div className="mt-2">
            <Button variant="ghost" size="sm" onClick={() => setShowTrace(!showTrace)} className="text-xs text-gray-500 hover:text-gray-900 dark:hover:text-gray-100">
              {showTrace ? "Ocultar" : "Mostrar"} Rastro de Execução
              <ChevronDown className={`w-4 h-4 ml-1 transition-transform ${showTrace ? "rotate-180" : ""}`} />
            </Button>
            {showTrace && <TraceView trace={msg.trace} />}
          </div>
        )}
      </div>
    </div>
  )
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [settings, setSettings] = useState<Settings | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [sessionId] = useState(() => `session_${Date.now()}`);

  useEffect(() => {
    try {
      const savedSettings = localStorage.getItem("app_settings");
      if (savedSettings) {
        setSettings(JSON.parse(savedSettings));
      } else {
        setSettings({ openai_api_key: "", gemini_api_key: "", model_provider: "openai", model_name: "gpt-4.1-turbo" });
      }
    } catch (error) {
      console.error("Failed to parse settings from localStorage", error);
    }
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSettingsChange = (newSettings: Settings) => {
    setSettings(newSettings);
    localStorage.setItem("app_settings", JSON.stringify(newSettings));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading || !settings) return;

    const userMessage: Message = { id: Date.now().toString(), role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      const response = await fetch("http://localhost:8000/invoke", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          user_id: "user123",
          content: input,
          settings: {
            model_provider: settings.model_provider,
            model_name: settings.model_name,
            api_keys: { openai_api_key: settings.openai_api_key, gemini_api_key: settings.gemini_api_key }
          }
        })
      });

      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      const result = await response.json();

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: <pre className="text-sm whitespace-pre-wrap">{JSON.stringify(result.output?.response, null, 2)}</pre>,
        trace: result.trace,
      };
      setMessages(prev => [...prev, assistantMessage]);

    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `Houve um erro ao conectar com o backend. Detalhes: ${error instanceof Error ? error.message : String(error)}`,
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50 dark:bg-gray-950 text-gray-900 dark:text-gray-50">
      <header className="p-4 border-b dark:border-gray-800 flex justify-between items-center bg-white dark:bg-gray-900">
        <h1 className="text-xl font-bold">Assistente de Estudos IA</h1>
        {settings && <SettingsDialog onSettingsChange={handleSettingsChange} currentSettings={settings} />}
      </header>

      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && (
           <div className="p-4 rounded-lg bg-blue-50 dark:bg-blue-900/20 self-start max-w-lg text-sm text-gray-800 dark:text-gray-200">
            <p>Olá! Bem-vindo ao seu assistente de estudos.</p>
            <p className="mt-2">Configure suas chaves de API no menu de <strong>Configurações</strong> e depois me diga o que você precisa. Por exemplo: <strong>"gerar plano de estudos"</strong> ou <strong>"listar objetivos"</strong>.</p>
          </div>
        )}
        {messages.map((msg) => (
          msg.role === 'user'
            ? <div key={msg.id} className="flex justify-end">
                <div className="p-3 rounded-lg max-w-lg bg-blue-500 text-white">
                  <div className="text-sm">{msg.content}</div>
                </div>
              </div>
            : <AssistantMessage key={msg.id} msg={msg} />
        ))}
        {isLoading && (
          <div className="flex justify-start">
            <div className="p-3 rounded-lg max-w-lg bg-gray-200 dark:bg-gray-800">
              <p className="text-sm animate-pulse">Pensando...</p>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <footer className="p-4 border-t dark:border-gray-800 bg-white dark:bg-gray-900">
        <form onSubmit={handleSubmit} className="flex items-center space-x-2">
          <Input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Digite sua mensagem..." className="flex-1" disabled={isLoading} />
          <Button type="submit" disabled={isLoading}>{isLoading ? "Enviando..." : "Enviar"}</Button>
        </form>
      </footer>
    </div>
  );
}
