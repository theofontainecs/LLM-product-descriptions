"use client"

import React, { useState } from 'react';
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import AvailableFilesPanel from "../components/AvailableFilesPanel";
import { useJobs } from "../contexts/JobContext";
import { useUpload } from "../contexts/UploadContext";


const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

const DocumentInOut: React.FC = () => {
  const { 
    addJob, 
    currentProcessing, 
    startProcessing, 
    updateProgress, 
    stopProcessing,
    hasTranslation,
    hasDescription,
    setHasTranslation,
    setHasDescription 
  } = useJobs();
  const { uploadState, setSelectedFile, setFileInfo, setJobId } = useUpload();
  
  const [isUploading, setIsUploading] = useState(false);
  const [customName, setCustomName] = useState(''); // Nouveau state pour le nom personnalisé
  const [refreshTrigger, setRefreshTrigger] = useState(0); // Trigger pour refresh des fichiers

  const { selectedFile, fileInfo, jobId } = uploadState;
  
  const isProcessing = currentProcessing?.isProcessing ?? false;
  const progress = currentProcessing?.progress ?? 0;
  const statusMessage = currentProcessing?.statusMessage ?? "";
  const showProgress = currentProcessing?.showProgress ?? false;

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setFileInfo(null);
      setJobId(null);
      setHasTranslation(false);
      setHasDescription(false);
      stopProcessing();
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("Veuillez sélectionner un fichier");
      return;
    }

    setIsUploading(true);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await fetch(`${VITE_API_BASE_URL}/api/upload-excel`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Erreur ${response.status}`);
      }

      const result = await response.json();
      setJobId(result.job_id);
      setFileInfo(result);

    } catch (error) {
      console.error('Erreur upload:', error);
      alert('Erreur lors de l\'upload');
    } finally {
      setIsUploading(false);
    }
  };

  const handleProcess = async () => {
    if (!jobId || !fileInfo) return;

    startProcessing(jobId, "Lancement du traitement...");

    try {
      const requestBody = customName.trim() ? { custom_name: customName.trim() } : {};
      
      const response = await fetch(`${VITE_API_BASE_URL}/api/translate/${jobId}`, { 
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      });
      if (!response.ok) throw new Error(`Erreur ${response.status}`);

      let status = null;
      while (true) {
        const res = await fetch(`${VITE_API_BASE_URL}/api/status/${jobId}`);
        status = await res.json();
        updateProgress(status.progress ?? 0, status.message || "");
        console.log(`🔄 Translation Status: ${status.status}, Progress: ${status.progress}%, Message: ${status.message}`);
        if (status.status === "completed") break;
        if (status.status === "error") throw new Error(status.message);
        await new Promise(r => setTimeout(r, 1000));
      }

      // Ajouter le job au contexte pour l'affichage permanent
      addJob(jobId, 'translation', fileInfo?.filename);
      setHasTranslation(true);
      
      updateProgress(100, "Traitement terminé avec succès !");
      // Déclencher un refresh des fichiers après un délai
      setTimeout(() => {
        stopProcessing();
        setRefreshTrigger(prev => prev + 1); // Trigger refresh
      }, 2000);

    } catch (error) {
      console.error('Erreur traitement:', error);
      alert('Erreur lors du traitement');
      stopProcessing();
    }
  };


  const handleGenerateDescription = async () => {
    if (!jobId || !fileInfo) return;

    startProcessing(jobId, "Génération de la description...");

    try {
      const requestBody = customName.trim() ? { custom_name: customName.trim() } : {};
      
      const response = await fetch(`${VITE_API_BASE_URL}/api/generate-description/${jobId}`, { 
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      });
      if (!response.ok) throw new Error(`Erreur ${response.status}`);

      let status = null;
      while (true) {
        const res = await fetch(`${VITE_API_BASE_URL}/api/status/${jobId}`);
        status = await res.json();
        updateProgress(status.progress ?? 0, status.message || "");
        console.log(`🔄 Description Status: ${status.status}, Progress: ${status.progress}%, Message: ${status.message}`);
        if (status.status === "completed") break;
        if (status.status === "error") throw new Error(status.message);
        await new Promise(r => setTimeout(r, 1000));
      }

      // Ajouter le job au contexte pour l'affichage permanent
      addJob(jobId, 'description', fileInfo?.filename);
      setHasDescription(true);
      
      updateProgress(100, "Description générée avec succès !");
      // Déclencher un refresh des fichiers après un délai
      setTimeout(() => {
        stopProcessing();
        setRefreshTrigger(prev => prev + 1); // Trigger refresh
      }, 2000);

    } catch (error) {
      console.error('Erreur génération description:', error);
      alert('Erreur lors de la génération de la description');
      stopProcessing();
    }
  };

  const [isGeneratingCombined, setIsGeneratingCombined] = useState(false);

  const handleGenerateCombined = async () => {
    if (!jobId || !hasTranslation || !hasDescription) {
      alert('Veuillez d\'abord traduire et générer la description.');
      return;
    }

    setIsGeneratingCombined(true);

    try {
      const requestBody = customName.trim() ? { custom_name: customName.trim() } : {};
      
      const response = await fetch(`${VITE_API_BASE_URL}/api/generate-combined/${jobId}`, { 
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      });
      
      if (!response.ok) {
        throw new Error(`Erreur ${response.status}`);
      }

      const result = await response.json();
      console.log('Combined file generation result:', result);
      
      // Ajouter un job pour déclencher le refresh du panel des fichiers
      addJob(jobId, 'combined', fileInfo?.filename);
      
      // Déclencher un refresh des fichiers
      setTimeout(() => {
        setRefreshTrigger(prev => prev + 1);
      }, 1000);
      
    } catch (error) {
      console.error('Erreur génération fichier combiné:', error);
      alert('Erreur lors de la génération du fichier combiné');
    } finally {
      setIsGeneratingCombined(false);
    }
  };

  return (
    <div className='grid grid-cols-2 gap-8 m-8 mt-4'>
      {/* Left column - Input */}
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Upload fichier</CardTitle>
          </CardHeader>
          <CardContent>
            <Input
              type='file'
              accept='.xlsx, .csv'
              onChange={handleFileChange}
              disabled={isProcessing}
            />
            {selectedFile && (
              <p className="mt-2 text-sm">Fichier: {selectedFile.name}</p>
            )}
          </CardContent>
        </Card>

        <Button
          className='w-full'
          onClick={handleUpload}
          disabled={(isProcessing || isUploading) || !selectedFile}
        >
          {isUploading ? 'Upload en cours...' : 'Upload fichier'}
        </Button>

        {/* Affichage des informations du fichier uploadé */}
        {fileInfo && (
          <Card>
            <CardContent className="pt-6">
              <p><strong>Fichier:</strong> {fileInfo.filename}</p>
              <p><strong>Lignes:</strong> {fileInfo.rows}</p>
              <p><strong>Colonnes:</strong> {fileInfo.columns.length}</p>
            </CardContent>
          </Card>
        )}

        {/* Nom personnalisé pour les fichiers de sortie */}
        {jobId && (
          <Card>
            <CardHeader>
              <CardTitle>Nom personnalisé (optionnel)</CardTitle>
            </CardHeader>
            <CardContent>
              <Input
                type="text"
                placeholder="Ex: alexandre"
                value={customName}
                onChange={(e) => setCustomName(e.target.value)}
                disabled={isProcessing}
                maxLength={50}
              />
              <p className="mt-2 text-xs text-gray-500">
                Si renseigné, les fichiers de sortie auront ce nom. 
                Ex: "translation-main-alexandre.xlsx"
              </p>
            </CardContent>
          </Card>
        )}

        <div className="space-y-2">
          <Button
            className='w-full'
            onClick={handleProcess}
            disabled={isProcessing || !jobId}
            variant="outline"
          >
            {'Traduire'}
          </Button>
          <Button
            className='w-full'
            onClick={handleGenerateDescription}
            disabled={isProcessing || !jobId}
            variant="outline"
          >
            {'Générer description'}
          </Button>
          <Button
            className='w-full'
            onClick={handleGenerateCombined}
            disabled={
              isProcessing ||
              isGeneratingCombined ||
              !jobId ||
              !hasTranslation ||
              !hasDescription
            }
          >
            {'Générer fichier combiné'}
          </Button>
        </div>

        {showProgress && (
          <Card>
            <CardContent className="pt-6">
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Progression</span>
                  <span>{progress}%</span>
                </div>
                <Progress value={progress} className="w-full" />
                <p className="text-xs text-muted-foreground">
                  {statusMessage}
                </p>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Right column - Output */}
      <div className="space-y-6">
        <AvailableFilesPanel key={refreshTrigger} />
      </div>
    </div>
  );
};

export default DocumentInOut;