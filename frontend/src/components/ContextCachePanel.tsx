import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardContent, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { FileText, Calendar, HardDrive, Trash2 } from "lucide-react";

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

interface TrainingBook {
  filename: string;
  name: string;
  size: number;
  modified: number;
  sections_count: number;
  error?: string;
}

const ContextCachePanel: React.FC = () => {
  const [trainingBooks, setTrainingBooks] = useState<TrainingBook[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState<string | null>(null);

  useEffect(() => {
    const fetchTrainingBooks = async () => {
      try {
        const res = await fetch(`${VITE_API_BASE_URL}/api/context-cache`);
        if (!res.ok) {
          throw new Error(`Erreur ${res.status}`);
        }
        const data = await res.json();
        setTrainingBooks(data.training_books || []);
      } catch (err) {
        console.error('Erreur lors de la récupération des training books:', err);
        setError(err instanceof Error ? err.message : 'Erreur inconnue');
      } finally {
        setLoading(false);
      }
    };

    fetchTrainingBooks();
  }, []);

  const handleDelete = async (filename: string) => {
    const confirmed = window.confirm(
      `Êtes-vous sûr de vouloir supprimer le training book "${filename}" ?\n\nCette action est irréversible.`
    );
    
    if (!confirmed) return;

    setDeleting(filename);
    try {
      const res = await fetch(`${VITE_API_BASE_URL}/api/context-cache/${filename}`, {
        method: 'DELETE',
      });
      
      if (!res.ok) {
        throw new Error(`Erreur ${res.status}`);
      }
      
      // Supprimer le fichier de la liste locale
      setTrainingBooks(prev => prev.filter(book => book.filename !== filename));
      
    } catch (err) {
      console.error('Erreur lors de la suppression:', err);
      alert(`Erreur lors de la suppression: ${err instanceof Error ? err.message : 'Erreur inconnue'}`);
    } finally {
      setDeleting(null);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (timestamp: number) => {
    return new Date(timestamp * 1000).toLocaleString('fr-FR');
  };

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Training Books Disponibles</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-400">Chargement...</p>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Training Books Disponibles</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-red-500">Erreur: {error}</p>
        </CardContent>
      </Card>
    );
  }

  if (trainingBooks.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Training Books Disponibles</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-400">Aucun training book trouvé dans le cache</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Training Books Disponibles</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {trainingBooks.map((book) => (
            <div 
              key={book.filename} 
              className={`border rounded-lg p-3 ${book.error ? 'border-red-200 bg-red-50' : 'border-gray-200'}`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  <FileText className={`h-4 w-4 ${book.error ? 'text-red-500' : 'text-blue-600'}`} />
                  <div>
                    <p className="text-sm font-medium">{book.name}</p>
                    <p className="text-xs text-gray-500">{book.filename}</p>
                  </div>
                </div>
                
                <div className="flex items-center gap-3">
                  <div className="text-right">
                    <div className="flex items-center gap-1 text-xs text-gray-500 mb-1">
                      <HardDrive className="h-3 w-3" />
                      {formatFileSize(book.size)}
                    </div>
                    <div className="flex items-center gap-1 text-xs text-gray-500">
                      <Calendar className="h-3 w-3" />
                      {formatDate(book.modified)}
                    </div>
                  </div>
                  
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleDelete(book.filename)}
                    disabled={deleting === book.filename}
                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                  >
                    {deleting === book.filename ? (
                      <span className="text-xs">...</span>
                    ) : (
                      <Trash2 className="h-4 w-4" />
                    )}
                  </Button>
                </div>
              </div>
              
              
              {book.error && (
                <div className="mt-2 text-xs text-red-500">
                  Erreur: {book.error}
                </div>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
};

export default ContextCachePanel;
