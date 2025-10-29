import React from 'react';
import { Card, CardHeader, CardContent, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Download, FileText, FileSpreadsheet } from "lucide-react";

interface ProcessedFile {
  job_id: string;
  translation_main?: { filename: string; path: string };
  translation_detailed?: { filename: string; path: string };
  description_main?: { filename: string; path: string };
  combined_main?: { filename: string; path: string };
  [key: string]: { filename: string; path: string } | string | undefined;
}

interface ProcessedFilesPanelProps {
  processedFile: ProcessedFile | null;
  isProcessing: boolean;
  statusMessage: string;
  downloadFile: (fileKey: string) => void;
}

const ProcessedFilesPanel: React.FC<ProcessedFilesPanelProps> = ({
  processedFile,
  isProcessing,
  statusMessage,
  downloadFile,
}) => {
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Fichiers de sortie</CardTitle>
        </CardHeader>
        <CardContent>
          {processedFile ? (
            <div className="space-y-4">
              {processedFile.translation_main && (
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <FileSpreadsheet className="h-4 w-4 text-green-600" />
                    <span>{processedFile.translation_main.filename}</span>
                  </div>
                  <Button size="sm" onClick={() => downloadFile('translation_main')}>
                    <Download className="h-4 w-4 mr-2" />
                    Télécharger
                  </Button>
                </div>
              )}
              {processedFile.translation_detailed && (
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <FileSpreadsheet className="h-4 w-4 text-blue-600" />
                    <span>{processedFile.translation_detailed.filename}</span>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => downloadFile('translation_detailed')}>
                    <FileSpreadsheet className="h-4 w-4 mr-2" />
                    Résultats détaillés
                  </Button>
                </div>
              )}
              {processedFile.description_main && (
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <FileSpreadsheet className="h-4 w-4 text-purple-600" />
                    <span>{processedFile.description_main.filename}</span>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => downloadFile('description_main')}>
                    <Download className="h-4 w-4 mr-2" />
                    Description
                  </Button>
                </div>
              )}
              {processedFile.combined_main && (
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <FileSpreadsheet className="h-4 w-4 text-purple-600" />
                    <span>{processedFile.combined_main.filename}</span>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => downloadFile('combined_file')}>
                    <Download className="h-4 w-4 mr-2" />
                    Fichier combiné
                  </Button>
                </div>
              )}
            </div>
          ) : (
            <div className="h-32 border-2 border-dashed border-gray-200 rounded-lg flex items-center justify-center">
              <div className="text-center text-muted-foreground">
                <FileText className="h-8 w-8 mx-auto mb-2 opacity-50" />
                <p>Les fichiers traîtés apparaîtront ici</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
      {isProcessing && (
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
              <span className="text-sm">{statusMessage}</span>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default ProcessedFilesPanel;
