import React, { createContext, useContext, useState, useEffect } from 'react';

interface FileInfo {
  filename: string;
  rows: number;
  columns: string[];
  job_id?: string;
}

interface UploadState {
  selectedFile: File | null;
  fileInfo: FileInfo | null;
  jobId: string | null;
}

interface UploadContextType {
  uploadState: UploadState;
  setSelectedFile: (file: File | null) => void;
  setFileInfo: (info: FileInfo | null) => void;
  setJobId: (id: string | null) => void;
  resetUpload: () => void;
}

const UploadContext = createContext<UploadContextType | undefined>(undefined);

export const UploadProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [uploadState, setUploadState] = useState<UploadState>({
    selectedFile: null,
    fileInfo: null,
    jobId: null,
  });

  // Sauvegarder l'état (sauf le fichier) dans localStorage
  useEffect(() => {
    const stateToSave = {
      fileInfo: uploadState.fileInfo,
      jobId: uploadState.jobId,
    };
    localStorage.setItem('uploadState', JSON.stringify(stateToSave));
  }, [uploadState.fileInfo, uploadState.jobId]);

  // Charger l'état depuis localStorage au démarrage
  useEffect(() => {
    const savedState = localStorage.getItem('uploadState');
    if (savedState) {
      try {
        const parsed = JSON.parse(savedState);
        setUploadState(prev => ({
          ...prev,
          fileInfo: parsed.fileInfo,
          jobId: parsed.jobId,
        }));
      } catch (error) {
        console.error('Erreur lors du chargement de l\'état d\'upload:', error);
      }
    }
  }, []);

  const setSelectedFile = (file: File | null) => {
    setUploadState(prev => ({ ...prev, selectedFile: file }));
  };

  const setFileInfo = (info: FileInfo | null) => {
    setUploadState(prev => ({ ...prev, fileInfo: info }));
  };

  const setJobId = (id: string | null) => {
    setUploadState(prev => ({ ...prev, jobId: id }));
  };

  const resetUpload = () => {
    setUploadState({
      selectedFile: null,
      fileInfo: null,
      jobId: null,
    });
    localStorage.removeItem('uploadState');
  };

  return (
    <UploadContext.Provider value={{
      uploadState,
      setSelectedFile,
      setFileInfo,
      setJobId,
      resetUpload
    }}>
      {children}
    </UploadContext.Provider>
  );
};

export const useUpload = () => {
  const context = useContext(UploadContext);
  if (context === undefined) {
    throw new Error('useUpload must be used within an UploadProvider');
  }
  return context;
};
