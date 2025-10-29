import React, { useEffect, useState } from 'react';
import { Card, CardHeader, CardContent, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Download, FileSpreadsheet, Calendar, HardDrive, RefreshCw, Trash2 } from "lucide-react";

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

interface FileData {
  filename: string;
  type: string;
  size: number;
  modified: number;
  download_url: string;
}

const AvailableFilesPanel: React.FC = () => {
  const [allFiles, setAllFiles] = useState<FileData[]>([]);
  const [loading, setLoading] = useState(true);

  // Fonction pour récupérer les fichiers
  const fetchAllFiles = async () => {
    try {
      setLoading(true);
      const res = await fetch(`${VITE_API_BASE_URL}/api/all-files`);
      if (res.ok) {
        const data = await res.json();
        setAllFiles(data.files || []);
      } else {
        console.error('Erreur lors de la récupération des fichiers:', res.statusText);
        setAllFiles([]);
      }
    } catch (error) {
      console.error('Erreur lors de la récupération des fichiers:', error);
      setAllFiles([]);
    } finally {
      setLoading(false);
    }
  };

  // Récupération initiale des fichiers (plus de refresh automatique)
  useEffect(() => {
    fetchAllFiles();
  }, []);

  const downloadFile = async (filename: string, downloadUrl: string) => {
    try {
      const response = await fetch(`${VITE_API_BASE_URL}${downloadUrl}`);
      if (!response.ok) {
        throw new Error(`Erreur ${response.status}`);
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Erreur téléchargement:', error);
      alert('Erreur lors du téléchargement');
    }
  };

  const deleteFile = async (filename: string) => {
    if (!confirm(`Êtes-vous sûr de vouloir supprimer le fichier "${filename}" ?`)) {
      return;
    }

    try {
      const response = await fetch(`${VITE_API_BASE_URL}/api/delete-file/${filename}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error(`Erreur ${response.status}`);
      }

      // Actualiser la liste des fichiers après suppression
      await fetchAllFiles();
      
    } catch (error) {
      console.error('Erreur suppression:', error);
      alert('Erreur lors de la suppression du fichier');
    }
  };

  const getFileIcon = (fileType: string) => {
    const iconMap = {
      translation_main: "text-green-600",
      translation_detailed: "text-blue-600", 
      description_main: "text-purple-600",
      combined_main: "text-orange-600"
    };
    return iconMap[fileType as keyof typeof iconMap] || "text-gray-600";
  };

  const getFileLabel = (fileType: string) => {
    const labelMap = {
      translation_main: "Traduction principale",
      translation_detailed: "Traduction détaillée",
      description_main: "Description produit",
      combined_main: "Fichier combiné"
    };
    return labelMap[fileType as keyof typeof labelMap] || fileType;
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

  const truncateFilename = (filename: string, maxLength: number = 30): string => {
    if (filename.length <= maxLength) return filename;
    
    const extension = filename.split('.').pop();
    const nameWithoutExtension = filename.substring(0, filename.lastIndexOf('.'));
    
    if (extension) {
      const maxNameLength = maxLength - extension.length - 4; // -4 for "..." and "."
      return `${nameWithoutExtension.substring(0, maxNameLength)}...${extension}`;
    }
    
    return `${filename.substring(0, maxLength - 3)}...`;
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Fichiers disponibles</CardTitle>
              <Button
                size="sm"
                variant="outline"
                onClick={fetchAllFiles}
                disabled={loading}
              >
                <RefreshCw className={`h-4 w-4 mr-1 ${loading ? 'animate-spin' : ''}`} />
                Actualiser
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-gray-400">Chargement...</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (allFiles.length === 0) {
    return (
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Fichiers disponibles</CardTitle>
              <Button
                size="sm"
                variant="outline"
                onClick={fetchAllFiles}
                disabled={loading}
              >
                <RefreshCw className={`h-4 w-4 mr-1 ${loading ? 'animate-spin' : ''}`} />
                Actualiser
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-gray-400">Aucun fichier traité disponible</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Fichiers disponibles ({allFiles.length})</CardTitle>
            <Button
              size="sm"
              variant="outline"
              onClick={fetchAllFiles}
              disabled={loading}
            >
              <RefreshCw className={`h-4 w-4 mr-1 ${loading ? 'animate-spin' : ''}`} />
              Actualiser
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {allFiles.map((file, index) => (
              <div key={index} className="border rounded-lg p-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <FileSpreadsheet className={`h-4 w-4 ${getFileIcon(file.type)}`} />
                    <div>
                      <p className="text-sm font-medium">{getFileLabel(file.type)}</p>
                      <p className="text-xs text-gray-500">{truncateFilename(file.filename)}</p>
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-3">
                    <div className="text-right">
                      <div className="flex items-center gap-1 text-xs text-gray-500 mb-1">
                        <HardDrive className="h-3 w-3" />
                        {formatFileSize(file.size)}
                      </div>
                      <div className="flex items-center gap-1 text-xs text-gray-500">
                        <Calendar className="h-3 w-3" />
                        {formatDate(file.modified)}
                      </div>
                    </div>
                    
                    <Button
                      size="sm"
                      onClick={() => downloadFile(file.filename, file.download_url)}
                    >
                      <Download className="h-4 w-4 mr-1" />
                      Télécharger
                    </Button>
                    
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={() => deleteFile(file.filename)}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default AvailableFilesPanel;
