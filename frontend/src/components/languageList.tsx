import React from 'react';
import type { LanguageRule } from '../types/language';

interface LanguageListProps {
  languages: LanguageRule[];
  selectedLanguage: string | null;
  onLanguageSelect: (id: string) => void;
}

/**
Component to display and manage the list of languages
with options to add, select, and delete languages.
It includes a form to add new languages and displays
each language with its name, code, and glossary status.
It also allows selecting a language to view or edit its details.
*/

const LanguageList: React.FC<LanguageListProps> = ({
  languages,
  selectedLanguage,
  onLanguageSelect,
}) => {
  return (
    <div className="col-span-4 bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold">Langues</h2>
      </div>

      {/* Languages List */}
      <div className="space-y-2">
        {languages.map((language) => (
          <div
            key={language.name}
            className={`flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors ${
              selectedLanguage === language.name
                ? 'bg-blue-100 border-blue-300 border'
                : 'bg-gray-50 hover:bg-gray-100'
            }`}
            onClick={() => onLanguageSelect(language.name)}
          >
            <div>
              <p className="font-medium">{language.name}</p>
              <p className="text-xs text-blue-600">
                {language.total_terms} termes dans le glossaire
              </p>
              <p className="text-xs text-yellow-600">
                {language.pending_terms} en attente
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default LanguageList;