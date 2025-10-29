import React, { createContext, useContext, useState, useEffect } from 'react';

interface JobInfo {
  jobId: string;
  type: 'translation' | 'description' | 'combined';
  timestamp: number;
  filename?: string;
  isProcessing?: boolean;
  progress?: number;
  statusMessage?: string;
}

interface ProcessingState {
  jobId: string;
  isProcessing: boolean;
  progress: number;
  statusMessage: string;
  showProgress: boolean;
}

interface JobContextType {
  jobs: JobInfo[];
  currentProcessing: ProcessingState | null;
  hasTranslation: boolean;
  hasDescription: boolean;
  addJob: (jobId: string, type: 'translation' | 'description' | 'combined', filename?: string) => void;
  removeJob: (jobId: string) => void;
  clearJobs: () => void;
  startProcessing: (jobId: string, message?: string) => void;
  updateProgress: (progress: number, message?: string) => void;
  stopProcessing: () => void;
  setHasTranslation: (value: boolean) => void;
  setHasDescription: (value: boolean) => void;
}

const JobContext = createContext<JobContextType | undefined>(undefined);

export const JobProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [jobs, setJobs] = useState<JobInfo[]>([]);
  const [currentProcessing, setCurrentProcessing] = useState<ProcessingState | null>(null);
  const [hasTranslation, setHasTranslation] = useState(false);
  const [hasDescription, setHasDescription] = useState(false);

  useEffect(() => {
    const savedJobs = localStorage.getItem('processedJobs');
    if (savedJobs) {
      try {
        setJobs(JSON.parse(savedJobs));
      } catch (error) {
        console.error('Erreur lors du chargement des jobs:', error);
      }
    }
    
    const savedHasTranslation = localStorage.getItem('hasTranslation');
    const savedHasDescription = localStorage.getItem('hasDescription');
    if (savedHasTranslation) setHasTranslation(JSON.parse(savedHasTranslation));
    if (savedHasDescription) setHasDescription(JSON.parse(savedHasDescription));
  }, []);

  // Sauvegarder dans localStorage à chaque changement
  useEffect(() => {
    localStorage.setItem('processedJobs', JSON.stringify(jobs));
  }, [jobs]);

  // Sauvegarder les états de génération dans localStorage
  useEffect(() => {
    localStorage.setItem('hasTranslation', JSON.stringify(hasTranslation));
  }, [hasTranslation]);

  useEffect(() => {
    localStorage.setItem('hasDescription', JSON.stringify(hasDescription));
  }, [hasDescription]);

  const addJob = (jobId: string, type: 'translation' | 'description' | 'combined', filename?: string) => {
    setJobs(prev => {
      // Supprimer tous les jobs ayant le même jobId (quel que soit le type)
      const filtered = prev.filter(job => job.jobId !== jobId);
      return [
        ...filtered,
        {
          jobId,
          type,
          timestamp: Date.now(),
          filename
        }
      ];
    });
  };

  const removeJob = (jobId: string) => {
    setJobs(prev => prev.filter(job => job.jobId !== jobId));
  };

  const clearJobs = () => {
    setJobs([]);
    setHasTranslation(false);
    setHasDescription(false);
    localStorage.removeItem('processedJobs');
    localStorage.removeItem('hasTranslation');
    localStorage.removeItem('hasDescription');
  };

  const startProcessing = (jobId: string, message = "Traitement en cours...") => {
    setCurrentProcessing({
      jobId,
      isProcessing: true,
      progress: 0,
      statusMessage: message,
      showProgress: true
    });
  };

  const updateProgress = (progress: number, message?: string) => {
    setCurrentProcessing(prev => 
      prev ? {
        ...prev,
        progress,
        statusMessage: message || prev.statusMessage
      } : null
    );
  };

  const stopProcessing = () => {
    setCurrentProcessing(null);
  };

  return (
    <JobContext.Provider value={{ 
      jobs, 
      currentProcessing,
      hasTranslation,
      hasDescription,
      addJob, 
      removeJob, 
      clearJobs,
      startProcessing,
      updateProgress,
      stopProcessing,
      setHasTranslation,
      setHasDescription
    }}>
      {children}
    </JobContext.Provider>
  );
};

export const useJobs = () => {
  const context = useContext(JobContext);
  if (context === undefined) {
    throw new Error('useJobs must be used within a JobProvider');
  }
  return context;
};
