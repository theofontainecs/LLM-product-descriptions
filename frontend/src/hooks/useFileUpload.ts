import { useState, useCallback } from 'react';

interface FileInfo {
  filename: string;
  rows: number;
  columns: string[];
  job_id?: string;
}

interface UseFileUploadReturn {
  selectedFile: File | null;
  fileInfo: FileInfo | null;
  jobId: string | null;
  isUploading: boolean;
  setSelectedFile: (file: File | null) => void;
  setFileInfo: (info: FileInfo | null) => void;
  setJobId: (id: string | null) => void;
  setIsUploading: (uploading: boolean) => void;
  resetUpload: () => void;
}

export const useFileUpload = (): UseFileUploadReturn => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [fileInfo, setFileInfo] = useState<FileInfo | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);

  const resetUpload = useCallback(() => {
    setSelectedFile(null);
    setFileInfo(null);
    setJobId(null);
    setIsUploading(false);
  }, []);

  return {
    selectedFile,
    fileInfo,
    jobId,
    isUploading,
    setSelectedFile,
    setFileInfo,
    setJobId,
    setIsUploading,
    resetUpload
  };
};
