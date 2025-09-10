"use client"

import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

// Define the structure of our settings
interface Settings {
  openai_api_key: string;
  gemini_api_key: string;
  model_provider: 'openai' | 'gemini';
  model_name: string;
}

// Define the models available
const models = {
  openai: ["gpt-4.1-turbo", "gpt-4o", "gpt-3.5-turbo"],
  gemini: ["gemini-2.5-flash", "gemini-1.5-pro", "gemini-1.0-pro"],
};

export function SettingsDialog({ onSettingsChange, currentSettings }: { onSettingsChange: (settings: Settings) => void; currentSettings: Settings | null }) {
  const [isOpen, setIsOpen] = useState(false);
  const [localSettings, setLocalSettings] = useState<Settings>({
    openai_api_key: "",
    gemini_api_key: "",
    model_provider: "openai",
    model_name: "gpt-4.1-turbo",
  });

  useEffect(() => {
    if (currentSettings) {
      setLocalSettings(currentSettings);
    }
  }, [currentSettings]);

  const handleSave = () => {
    onSettingsChange(localSettings);
    setIsOpen(false);
  };

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        <Button variant="outline">Configurações</Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Configurações</DialogTitle>
          <DialogDescription>
            Configure as chaves de API e o modelo de linguagem a ser utilizado.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4 py-4">
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="openai-key" className="text-right">
              OpenAI Key
            </Label>
            <Input
              id="openai-key"
              value={localSettings.openai_api_key}
              onChange={(e) => setLocalSettings(s => ({ ...s, openai_api_key: e.target.value }))}
              className="col-span-3"
              type="password"
            />
          </div>
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="gemini-key" className="text-right">
              Gemini Key
            </Label>
            <Input
              id="gemini-key"
              value={localSettings.gemini_api_key}
              onChange={(e) => setLocalSettings(s => ({ ...s, gemini_api_key: e.target.value }))}
              className="col-span-3"
              type="password"
            />
          </div>
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="provider" className="text-right">
              Provedor
            </Label>
            <select
              id="provider"
              value={localSettings.model_provider}
              onChange={(e) => {
                const newProvider = e.target.value as 'openai' | 'gemini';
                setLocalSettings({
                  ...localSettings,
                  model_provider: newProvider,
                  model_name: models[newProvider][0], // Reset to the first model of the new provider
                });
              }}
              className="col-span-3 p-2 border rounded-md dark:bg-gray-700 dark:border-gray-600"
            >
              <option value="openai">OpenAI</option>
              <option value="gemini">Gemini</option>
            </select>
          </div>
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="model" className="text-right">
              Modelo
            </Label>
            <select
              id="model"
              value={localSettings.model_name}
              onChange={(e) => setLocalSettings(s => ({ ...s, model_name: e.target.value }))}
              className="col-span-3 p-2 border rounded-md dark:bg-gray-700 dark:border-gray-600"
            >
              {models[localSettings.model_provider].map(model => (
                <option key={model} value={model}>{model}</option>
              ))}
            </select>
          </div>
        </div>
        <DialogFooter>
          <Button onClick={handleSave}>Salvar</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
