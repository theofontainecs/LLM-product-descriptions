import { useState, useEffect } from 'react';
import type { LanguageRule, GlossaryEntry } from '../types/language';
import { fetchGlossary, patchGlossaryEntryStatus, addGlossaryEntry } from '../utils/glossaryApi';
import { updateLanguageRules } from '../utils/rulesApi';

/**
 * Custom hook to manage language configuration and glossary entries
 * Provides state and handlers for adding, deleting, updating languages and glossary entries
 */

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

export const useLanguageConfiguration = () => {
  const [selectedLanguage, setSelectedLanguage] = useState<string | null>(null);
  const [languages, setLanguages] = useState<LanguageRule[]>([]);
  const [loadingGlossaries, setLoadingGlossaries] = useState(false);
  const [savingRules, setSavingRules] = useState(false);

  // Charger la liste des langues (sans glossaire) au montage
  useEffect(() => {
    setLoadingGlossaries(true);
    fetch(`${VITE_API_BASE_URL}/api/languages`)
      .then(res => res.json())
      .then((data: { languages: Array<{ 
        language: string; 
        rules?: string; 
        total_terms: number; 
        pending_terms: number; 
        approved_terms: number; 
        rejected_terms: number; 
      }> }) => {
        // data.languages est un tableau d'objets { language, rules, ... }
        const langs: LanguageRule[] = data.languages.map((lang) => ({
          name: lang.language,
          rules: lang.rules || '',
          glossary: [], // Glossaire chargé dynamiquement
          total_terms: lang.total_terms,
          pending_terms: lang.pending_terms,
          approved_terms: lang.approved_terms,
          rejected_terms: lang.rejected_terms
        }));
        setLanguages(langs);
        setLoadingGlossaries(false);
      })
      .catch(() => {
        setLanguages([]);
        setLoadingGlossaries(false);
      });
  }, []);

  // Recharger le glossaire à chaque changement de langue sélectionnée
  useEffect(() => {
    if (!selectedLanguage) return;
    setLoadingGlossaries(true);
    fetchGlossary(selectedLanguage)
      .then((glossaryData) => {
        const glossary: GlossaryEntry[] = Object.values(glossaryData.glossary || {}).flat() as GlossaryEntry[];
        setLanguages(langs => langs.map(l =>
          l.name === selectedLanguage ? { ...l, glossary } : l
        ));
        setLoadingGlossaries(false);
      })
      .catch(() => {
        setLanguages(langs => langs.map(l =>
          l.name === selectedLanguage ? { ...l, glossary: [] } : l
        ));
        setLoadingGlossaries(false);
      });
  }, [selectedLanguage]);

  const handleUpdateRules = (id: string, newRules: string) => {
    setLanguages(languages.map(lang => 
      lang.name === id ? { ...lang, rules: newRules } : lang
    ));
  };

  const handleApproveEntry = async (languageName: string, entry: GlossaryEntry) => {
    try {
      await patchGlossaryEntryStatus(languageName, entry.category, entry.english_version, 'approved');
      setLanguages(languages => languages.map(lang =>
        lang.name === languageName
          ? {
              ...lang,
              glossary: lang.glossary.map(e =>
                e.english_version === entry.english_version && e.category === entry.category
                  ? { ...e, status: 'approved' }
                  : e
              )
            }
          : lang
      ));
    } catch (error) {
      console.error('Erreur lors de l\'approbation de l\'entrée:', error);
      alert('Erreur lors de l\'approbation de l\'entrée');
    }
  };

  const handleRejectEntry = async (languageName: string, entry: GlossaryEntry) => {
    try {
      await patchGlossaryEntryStatus(languageName, entry.category, entry.english_version, 'rejected');
      setLanguages(languages => languages.map(lang =>
        lang.name === languageName
          ? {
              ...lang,
              glossary: lang.glossary.map(e =>
                e.english_version === entry.english_version && e.category === entry.category
                  ? { ...e, status: 'rejected' }
                  : e
              )
            }
          : lang
      ));
    } catch (e) {
      console.error('Erreur lors du rejet de l\'entrée:', e);
      alert('Erreur lors du rejet de l\'entrée');
    }
  };

  const handleAddEntry = async (languageName: string, category: string, englishVersion: string, targetVersion: string) => {
      await addGlossaryEntry(languageName, category, englishVersion, targetVersion);
      const newEntry: GlossaryEntry = {
        language: languageName,
        category: category,
        english_version: englishVersion,
        target_version: targetVersion,
        status: 'pending'
      };
      
      setLanguages(languages => languages.map(lang =>
        lang.name === languageName
          ? {
              ...lang,
              glossary: [...lang.glossary, newEntry]
            }
          : lang
      ));
  };

  const handleSaveRules = async (languageName: string, rules: string) => {
    setSavingRules(true);
    try {
      await updateLanguageRules(languageName, rules);
      return { success: true };
    } catch (error) {
      console.error('Erreur lors de la sauvegarde des règles:', error);
      return { success: false, error };
    } finally {
      setSavingRules(false);
    }
  };

  const selectedLang = languages.find(lang => lang.name === selectedLanguage);

  return {
    // State
    selectedLanguage,
    languages,
    selectedLang,
    loadingGlossaries,
    savingRules,
    
    // Setters
    setSelectedLanguage,
    
    // Handlers
    handleUpdateRules,
    handleApproveEntry,
    handleRejectEntry,
    handleAddEntry,
    handleSaveRules,
  };
};