"use client"

import React, { useState, useEffect, useMemo } from 'react';
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { ArrowLeft, BookOpen, Languages, CameraIcon } from "lucide-react";
import type { SettingsPageProps } from '../types/language';
import { useLanguageConfiguration } from '../hooks/useLanguageConfiguration';
import LanguageList from '../components/languageList';
import GlossarySection from '../components/glossarySection';
import TrainingBookUpload from "./TrainingBookUpload";
import PackshotUpload from './PackshotUpload';
import PackshotsPanel from '../components/PackshotsPanel';
import ContextCachePanel from '../components/ContextCachePanel';
import Navbar from "../components/navbar";

/**
 * Page principale de configuration des langues
 * Permet de gérer les règles de traduction et les glossaires pour chaque langue
 */
const SettingsPage: React.FC<SettingsPageProps> = ({ onClose, onLogout }) => {
  const [activeTab, setActiveTab] = useState<'training' | 'languages' | 'packshots'>('training');
  const [, setCollections] = useState<string[]>([]);
  const {
    selectedLanguage,
    languages,
    selectedLang,
    setSelectedLanguage,
    handleUpdateRules,
    handleApproveEntry,
    handleRejectEntry,
    handleAddEntry,
    handleSaveRules,
    savingRules,
  } = useLanguageConfiguration();

  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_BASE_URL || ''}/api/collections`)
      .then(res => res.json())
      .then(data => setCollections(data.collections || []))
      .catch(() => setCollections([]));
  }, []);
  // Gestion de la catégorie sélectionnée
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  
  // État pour les messages de sauvegarde
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Fonction pour sauvegarder les règles
  const handleSave = async () => {
    if (!selectedLang) return;
    
    const result = await handleSaveRules(selectedLang.name, selectedLang.rules);
    
    if (result.success) {
      setSaveMessage({ type: 'success', text: 'Règles sauvegardées avec succès!' });
    } else {
      setSaveMessage({ type: 'error', text: 'Erreur lors de la sauvegarde des règles.' });
    }
    
    // Effacer le message après 3 secondes
    setTimeout(() => setSaveMessage(null), 3000);
  };

  // Liste des catégories disponibles pour la langue sélectionnée
  const categories = useMemo(() => {
    if (!selectedLang) return [];
    const cats = Array.from(new Set(selectedLang.glossary.map(e => e.category)));
    return cats;
  }, [selectedLang]);

  // Glossaire filtré par catégorie
  const filteredGlossary = useMemo(() => {
    if (!selectedLang) return [];
    if (!selectedCategory) return selectedLang.glossary;
    return selectedLang.glossary.filter(e => e.category === selectedCategory);
  }, [selectedLang, selectedCategory]);

  return (
    <div className="w-full min-h-screen bg-amber">
      <div className="max-w-7xl mx-auto py-4 px-12">
        <Navbar onLogout={onLogout} />
        {/* Header */}
        <div className="flex items-center mb-8">
          <Button
            variant="outline" 
            size="icon"
            onClick={onClose} 
            className="mr-4"
          >
            <ArrowLeft className="h-4 w-4" />
          </Button>
          <h1 className="text-3xl font-bold text-gray-900">Configuration</h1>
        </div>

        {/* Onglets horizontaux */}
        <div className="flex space-x-4 mb-6">
          <Button
            variant={activeTab === 'training' ? "default" : "outline"}
            className="flex items-center justify-center px-6 py-2"
            onClick={() => setActiveTab('training')}
          >
            <BookOpen className="h-5 w-5 mr-2" />
            Training Book
          </Button>
          <Button
            variant={activeTab === 'packshots' ? "default" : "outline"}
            className="flex items-center justify-center px-6 py-2"
            onClick={() => setActiveTab('packshots')}
          >
            <CameraIcon className="h-5 w-5 mr-2" />
            Packshots
          </Button>
          <Button
            variant={activeTab === 'languages' ? "default" : "outline"}
            className="flex items-center justify-center px-6 py-2"
            onClick={() => setActiveTab('languages')}
          >
            <Languages className="h-5 w-5 mr-2" />
            Langues
          </Button>
        </div>

        {/* Content area */}
        <div className="bg-white rounded-lg shadow p-6">
          {activeTab === 'training' && (
            <div>
              <h2 className="text-xl font-semibold mb-4">Training Book</h2>
              <p className="mb-4 text-sm text-gray-600">
                L'utilisation du training book est détaillée dans le guide utilisateur.
                Il est recommandé de l'utiliser pour améliorer la qualité des traductions, notamment en fournissant un contexte supplémentaire sur la collection.
              </p>
              <TrainingBookUpload />
              
              <div className="mt-8">
                <ContextCachePanel />
              </div>
            </div>
          )}
          {activeTab === 'packshots' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-xl font-semibold mb-4">Upload Packshots</h2>
                <PackshotUpload />
              </div>
              
              <div>
                <h2 className="text-xl font-semibold mb-4">Gestion des Packshots</h2>
                <PackshotsPanel />
              </div>
            </div>
          )}
          {activeTab === 'languages' && (
            <div>
              <div className="flex">
                {/* Liste des langues */}
                <div className="w-1/3 pr-4">
                  <LanguageList
                    languages={languages}
                    selectedLanguage={selectedLanguage}
                    onLanguageSelect={setSelectedLanguage}
                  />
                </div>
                {/* Détail de la langue sélectionnée */}
                <div className="w-2/3">
                  <div className="mb-6">
                    <h2 className="text-xl font-semibold mb-2">
                      {selectedLang ? `Règles pour ${selectedLang.name}` : ""}      
                    </h2>
                    <p className="text-sm text-red-500 mb-4">
                      {selectedLang ? "Attention! Toute modification (règles de traduction et glossaire) est irréversible" : ""}
                    </p>
                  </div>
                  {selectedLang ? (
                    <div className="space-y-6">
                      {/* Translation Rules Section */}
                      <div>
                        <label className="block text-sm font-medium mb-2">
                          Règles de traduction
                        </label>
                      
                        {/* Message de sauvegarde */}
                        {saveMessage && (
                          <div className={`p-2 mb-3 rounded text-sm ${
                            saveMessage.type === 'success' 
                              ? 'bg-green-100 text-green-700 border border-green-300' 
                              : 'bg-red-100 text-red-700 border border-red-300'
                          }`}>
                            {saveMessage.text}
                          </div>
                        )}
                        
                        <Textarea
                          value={selectedLang.rules}
                          onChange={(e) => handleUpdateRules(selectedLang.name, e.target.value)}
                          rows={6}
                          className="w-full mb-3"
                          placeholder="Entrez les règles spécifiques pour cette langue..."
                        />

                        <Button
                          onClick={handleSave}
                          disabled={savingRules || !selectedLang}
                          className="px-4 py-2"
                          size="sm"
                        >
                          {savingRules ? 'Sauvegarde des règles ...' : 'Sauvegarder les règles'}
                        </Button>
                      </div>

                      {/* Glossary Section */}
                      <div>
                        <h3 className="text-lg font-semibold mb-4">Glossaire</h3>
                        {/* Sélecteur de catégorie */}
                        <div className="mb-4">
                          <label className="block text-sm font-medium mb-2">Catégorie</label>
                          <div className="flex flex-wrap gap-2">
                            <button
                              className={`px-3 py-1 rounded border ${selectedCategory === null ? 'bg-blue-600 text-white' : 'bg-white text-blue-600 border-blue-600'} transition`}
                              onClick={() => setSelectedCategory(null)}
                            >
                              Toutes
                            </button>
                            {categories.map(cat => (
                              <button
                                key={cat}
                                className={`px-3 py-1 rounded border ${selectedCategory === cat ? 'bg-blue-600 text-white' : 'bg-white text-blue-600 border-blue-600'} transition`}
                                onClick={() => setSelectedCategory(cat)}
                              >
                                {cat}
                              </button>
                            ))}
                          </div>
                        </div>
                        <GlossarySection
                          glossary={filteredGlossary}
                          languageName={selectedLang.name}
                          onApproveEntry={handleApproveEntry}
                          onRejectEntry={handleRejectEntry}
                          onAddEntry={handleAddEntry}
                        />
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-center justify-center h-64 text-gray-500">
                      <div className="text-center">
                        <p className="text-lg mb-2">Sélectionnez une langue</p>
                        <p>Choisissez une langue dans la liste pour modifier ses règles</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;