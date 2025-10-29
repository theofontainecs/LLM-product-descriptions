import React, { useState } from 'react';
import { Button } from "@/components/ui/button";
import { FileText } from "lucide-react";
import type { GlossaryEntry } from '../types/language';
import { getSortedGlossary, getStatusColor, getStatusText } from '../utils/glossaryUtils';


interface GlossarySectionProps {
  glossary: GlossaryEntry[];
  languageName: string;
  onApproveEntry: (languageCode: string, entry: GlossaryEntry) => void | Promise<void>;
  onRejectEntry: (languageCode: string, entry: GlossaryEntry) => void | Promise<void>;
  onAddEntry: (languageCode: string, category: string, englishVersion: string, targetVersion: string) => void | Promise<void>;
}

/**
    * Component to display and manage the glossary entries for a specific language.
    * It shows the list of terms with their translations, statuses, and actions to approve or reject entries.
    * It also displays statistics about the glossary entries.
    
*/

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

const GlossarySection: React.FC<GlossarySectionProps> = ({
  glossary,
  languageName,
  onApproveEntry,
  onRejectEntry,
  onAddEntry,
}) => {
  const [editingEntry, setEditingEntry] = useState<null | {id?: string; english_version: string; category: string; target_version: string}>(null);
  const [editValues, setEditValues] = useState<{english_version: string; target_version: string}>({english_version: '', target_version: ''});
  const [loadingEdit, setLoadingEdit] = useState(false);
  
  // États pour l'ajout d'une nouvelle entrée
  const [showAddForm, setShowAddForm] = useState(false);
  const [addValues, setAddValues] = useState<{english_version: string; target_version: string; category: string}>({
    english_version: '', 
    target_version: '', 
    category: ''
  });
  const [loadingAdd, setLoadingAdd] = useState(false);

  const handleEditClick = (entry: GlossaryEntry) => {
    setEditingEntry(entry);
    setEditValues({
      english_version: entry.english_version,
      target_version: entry.target_version,
    });
  };

  const handleEditChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setEditValues({ ...editValues, [e.target.name]: e.target.value });
  };

  const handleEditSave = async () => {
    if (!editingEntry) return;
    setLoadingEdit(true);
    try {
      const res = await fetch(`${VITE_API_BASE_URL}/api/glossary/${languageName}/${editingEntry.category}?old_english_version=${encodeURIComponent(editingEntry.english_version)}&new_english_version=${encodeURIComponent(editValues.english_version)}&new_target_version=${encodeURIComponent(editValues.target_version)}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
      });
      if (!res.ok) throw new Error('Erreur lors de la modification');
      // Met à jour localement le glossaire sans reload
      if (editingEntry) {
        const idx = glossary.findIndex(e => e.english_version === editingEntry.english_version && e.category === editingEntry.category);
        if (idx !== -1) {
          glossary[idx].english_version = editValues.english_version;
          glossary[idx].target_version = editValues.target_version;
        }
      }
      setEditingEntry(null);
    } catch (error) {
      alert('Erreur lors de la modification');
      console.error('Erreur lors de la modification du glossaire:', error);
    } finally {
      setLoadingEdit(false);
    }
  };

  const handleEditCancel = () => {
    setEditingEntry(null);
  };

  // Gestion de l'ajout d'une nouvelle entrée
  const handleAddChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setAddValues({ ...addValues, [e.target.name]: e.target.value });
  };

  const handleAddSave = async () => {
    if (!addValues.english_version || !addValues.target_version || !addValues.category) {
      alert('Veuillez remplir tous les champs');
      return;
    }
    
    setLoadingAdd(true);
    try {
      await onAddEntry(languageName, addValues.category, addValues.english_version, addValues.target_version);
      setAddValues({ english_version: '', target_version: '', category: '' });
      setShowAddForm(false);
    } catch (e: unknown) {
      // Afficher le message d'erreur spécifique ou un message générique
      const errorMessage = e instanceof Error ? e.message : 'Erreur lors de l\'ajout de l\'entrée';
      alert(errorMessage);
    } finally {
      setLoadingAdd(false);
    }
  };

  const handleAddCancel = () => {
    setAddValues({ english_version: '', target_version: '', category: '' });
    setShowAddForm(false);
  };

  // Obtenir les catégories disponibles
  const availableCategories = Array.from(new Set(glossary.map(entry => entry.category)));

  if (glossary.length === 0) {
    return (
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
        <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <p className="text-gray-500 mb-2">Chargement du glossaire...</p>
        <p className="text-sm text-gray-400">Lecture du fichier AMI_PARIS_Glossary_ENG-JPN.xlsx</p>
      </div>
    );
  }

  return (
    <>
      {/* Formulaire d'ajout d'une nouvelle entrée */}
      <div className="mb-4">
        {!showAddForm ? (
          <Button
            onClick={() => setShowAddForm(true)}
            className="bg-blue-600 hover:bg-blue-700 text-white"
            size="sm"
          >
            + Ajouter une entrée
          </Button>
        ) : (
          <div className="border rounded-lg p-4 bg-gray-50">
            <h4 className="text-sm font-medium mb-3">Ajouter une nouvelle entrée</h4>
            <div className="grid grid-cols-3 gap-3 mb-3">
              <div>
                <label className="block text-xs font-medium mb-1">Terme anglais</label>
                <input
                  name="english_version"
                  value={addValues.english_version}
                  onChange={handleAddChange}
                  className="border rounded px-2 py-1 w-full text-sm"
                  placeholder="Terme en anglais"
                  disabled={loadingAdd}
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Traduction</label>
                <input
                  name="target_version"
                  value={addValues.target_version}
                  onChange={handleAddChange}
                  className="border rounded px-2 py-1 w-full text-sm"
                  placeholder={`Traduction en ${languageName}`}
                  disabled={loadingAdd}
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Catégorie</label>
                <select
                  name="category"
                  value={addValues.category}
                  onChange={handleAddChange}
                  className="border rounded px-2 py-1 w-full text-sm"
                  disabled={loadingAdd}
                >
                  <option value="">Sélectionner une catégorie existante</option>
                  {availableCategories.map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="flex gap-2">
              <Button
                onClick={handleAddSave}
                disabled={loadingAdd || !addValues.english_version || !addValues.target_version || !addValues.category}
                className="bg-green-600 hover:bg-green-700 text-white"
                size="sm"
              >
                {loadingAdd ? 'Ajout...' : 'Ajouter'}
              </Button>
              <Button
                onClick={handleAddCancel}
                disabled={loadingAdd}
                variant="outline"
                size="sm"
              >
                Annuler
              </Button>
            </div>
          </div>
        )}
      </div>

      <div className="border rounded-lg overflow-hidden">
        <div className="bg-gray-50 px-4 py-2 border-b">
          <div className="grid grid-cols-12 gap-4 font-medium text-sm">
            <div className="col-span-4">Terme source (ENGLISH)</div>
            <div className="col-span-4">Traduction ({languageName.toUpperCase()})</div>
            <div className="col-span-2">Statut</div>
            <div className="col-span-2">Actions</div>
          </div>
        </div>
        <div className="max-h-64 overflow-y-auto">
          {getSortedGlossary(glossary).map((entry) => (
            <div key={entry.id || entry.english_version + entry.category} className="px-4 py-3 border-b last:border-b-0 hover:bg-gray-50">
              <div className="grid grid-cols-12 gap-4 items-center">
                {/* Si édition, afficher le formulaire inline */}
                {editingEntry && editingEntry.english_version === entry.english_version && editingEntry.category === entry.category ? (
                  <>
                    <div className="col-span-4 text-sm">
                      <input
                        name="english_version"
                        value={editValues.english_version}
                        onChange={handleEditChange}
                        className="border rounded px-2 py-1 w-full text-sm"
                        disabled={loadingEdit}
                      />
                    </div>
                    <div className="col-span-4 text-sm font-medium">
                      <input
                        name="target_version"
                        value={editValues.target_version}
                        onChange={handleEditChange}
                        className="border rounded px-2 py-1 w-full text-sm"
                        disabled={loadingEdit}
                      />
                    </div>
                    <div className="col-span-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(entry.status)}`}>
                        {getStatusText(entry.status)}
                      </span>
                    </div>
                    <div className="col-span-2 flex gap-1">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={handleEditSave}
                        className="text-blue-600 hover:text-blue-700 hover:bg-blue-50 p-1 h-auto"
                        disabled={loadingEdit}
                        title="Enregistrer"
                      >
                        💾
                      </Button>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={handleEditCancel}
                        className="text-gray-600 hover:text-gray-700 hover:bg-gray-50 p-1 h-auto"
                        disabled={loadingEdit}
                        title="Annuler"
                      >
                        ✕
                      </Button>
                    </div>
                  </>
                ) : (
                  <>
                    <div className="col-span-4 text-sm">{entry.english_version}</div>
                    <div className="col-span-4 text-sm font-medium">{entry.target_version}</div>
                    <div className="col-span-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(entry.status)}`}>
                        {getStatusText(entry.status)}
                      </span>
                    </div>
                    <div className="col-span-2 flex gap-1">
                      {entry.status !== 'approved' && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => onApproveEntry(languageName, entry)}
                          className="text-green-600 hover:text-green-700 hover:bg-green-50 p-1 h-auto"
                          title="Approuver"
                        >
                          ✓
                        </Button>
                      )}
                      {entry.status !== 'rejected' && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => onRejectEntry(languageName, entry)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50 p-1 h-auto"
                          title="Rejeter"
                        >
                          ✗
                        </Button>
                      )}
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleEditClick(entry)}
                        className="text-blue-600 hover:text-blue-700 hover:bg-blue-50 p-1 h-auto"
                        title="Éditer"
                      >
                        ✎
                      </Button>
                    </div>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Statistiques du glossaire */}
      <div className="mt-4 p-4 bg-gray-50 rounded-lg">
        <h4 className="text-sm font-medium mb-2">Statistiques</h4>
        <div className="flex gap-4 text-sm">
          <span className="text-yellow-600">
            En attente: {glossary.filter((e)=>e.status==="pending").length}
          </span>
          <span className="text-green-600">
            Approuvés: {glossary.filter((e)=>e.status==="approved").length}
          </span>
          <span className="text-red-600">
            Rejetés: {glossary.filter((e)=>e.status==="rejected").length}
          </span>
        </div>
      </div>
    </>
  );
};

export default GlossarySection;