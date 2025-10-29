import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardContent, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Search, Image, Folder, RefreshCw } from "lucide-react";

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

interface PackshotItem {
  name: string;
  path: string;
  size: number;
}

interface PackshotsResponse {
  total_count: number;
  filtered_count: number;
  packshots: PackshotItem[];
  search_term: string | null;
  error?: string;
}

interface PackshotsStats {
  total_count: number;
  total_size: number;
  extensions: Record<string, number>;
  error?: string;
}

const PackshotsPanel: React.FC = () => {
  const [packshots, setPackshots] = useState<PackshotItem[]>([]);
  const [stats, setStats] = useState<PackshotsStats | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStats = async () => {
    try {
      const response = await fetch(`${VITE_API_BASE_URL}/api/packshots/stats`);
      const data: PackshotsStats = await response.json();
      setStats(data);
    } catch (err) {
      console.error('Erreur lors du chargement des stats:', err);
    }
  };

  const fetchPackshots = async (search = '') => {
    setLoading(true);
    setError(null);
    try {
      const url = search 
        ? `${VITE_API_BASE_URL}/api/packshots?search=${encodeURIComponent(search)}`
        : `${VITE_API_BASE_URL}/api/packshots`;
      
      const response = await fetch(url);
      const data: PackshotsResponse = await response.json();
      
      if (data.error) {
        setError(data.error);
      } else {
        setPackshots(data.packshots);
      }
    } catch (err) {
      setError('Erreur lors du chargement des packshots');
      console.error('Erreur:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    fetchPackshots();
  }, []);

  const handleSearch = () => {
    fetchPackshots(searchTerm);
  };

  const handleClearSearch = () => {
    setSearchTerm('');
    fetchPackshots('');
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="space-y-6">
      {/* Statistiques */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Folder className="h-5 w-5" />
            Packshots - Statistiques
          </CardTitle>
        </CardHeader>
        <CardContent>
          {stats ? (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-muted-foreground">Total images</p>
                <p className="text-2xl font-bold">{stats.total_count}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Taille totale</p>
                <p className="text-lg font-semibold">{formatFileSize(stats.total_size)}</p>
              </div>
              {Object.keys(stats.extensions).length > 0 && (
                <div className="col-span-2">
                  <p className="text-sm text-muted-foreground mb-2">Types de fichiers</p>
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(stats.extensions).map(([ext, count]) => (
                      <span key={ext} className="px-2 py-1 bg-gray-100 text-xs rounded">
                        {ext}: {count}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="text-center py-4">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-gray-900 mx-auto"></div>
              <p className="text-sm text-muted-foreground mt-2">Chargement des statistiques...</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Recherche */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Search className="h-5 w-5" />
            Rechercher un packshot
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            <Input
              placeholder="Nom de l'image (ex: USH766...)"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            />
            <Button onClick={handleSearch} disabled={loading}>
              <Search className="h-4 w-4" />
            </Button>
            <Button 
              variant="outline" 
              onClick={handleClearSearch}
              disabled={loading}
            >
              <RefreshCw className="h-4 w-4" />
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Résultats */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Image className="h-5 w-5" />
            Résultats
            {searchTerm && (
              <span className="text-sm font-normal text-muted-foreground">
                pour "{searchTerm}"
              </span>
            )}
          </CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900 mx-auto"></div>
              <p className="text-sm text-muted-foreground mt-2">Recherche en cours...</p>
            </div>
          ) : error ? (
            <div className="text-center py-8">
              <p className="text-red-500">{error}</p>
            </div>
          ) : packshots.length === 0 ? (
            <div className="text-center py-8">
              <Image className="h-12 w-12 mx-auto text-gray-400 mb-2" />
              <p className="text-muted-foreground">
                {searchTerm ? 'Aucun packshot trouvé pour cette recherche' : 'Aucun packshot disponible'}
              </p>
            </div>
          ) : (
            <div className="space-y-2">
              <p className="text-sm text-muted-foreground mb-4">
                {packshots.length} résultat{packshots.length > 1 ? 's' : ''} trouvé{packshots.length > 1 ? 's' : ''}
              </p>
              <div className="max-h-96 overflow-y-auto space-y-2">
                {packshots.map((packshot, index) => (
                  <div key={index} className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50">
                    <div className="flex items-center gap-3">
                      <Image className="h-4 w-4 text-gray-500" />
                      <div>
                        <p className="font-medium">{packshot.name}</p>
                        <p className="text-xs text-muted-foreground">{packshot.path}</p>
                      </div>
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {formatFileSize(packshot.size)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default PackshotsPanel;
