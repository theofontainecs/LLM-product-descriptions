import React from "react";
import { Input } from "@/components/ui/input";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

const TrainingBookUpload: React.FC = () => {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Upload Training Book (PDF)</CardTitle>
      </CardHeader>
      <CardContent>
        <Input
          type='file'
          accept='.pdf'
          onChange={async (event) => {
            const file = event.target.files?.[0];
            if (!file) return;
            const collectionName = prompt("Nom de la collection (ex: fw23, ss25, w25, etc.) ?");
            if (!collectionName) return;
            const formData = new FormData();
            formData.append('file', file);
            try {
              const res = await fetch(`${VITE_API_BASE_URL}/api/upload-training-book/${collectionName}`, {
                method: 'POST',
                body: formData,
              });
              
              if (!res.ok) {
                const errorText = await res.text();
                console.error('Erreur server:', errorText);
                throw new Error(`Erreur ${res.status}: ${errorText}`);
              }
              
              const data = await res.json();
              alert(`Training book uploadé pour ${data.collection_name} avec succès !`);
              
              event.target.value = '';
              
            } catch (error) {
              console.error('Erreur upload training book:', error);
              const errorMessage = error instanceof Error ? error.message : 'Erreur inconnue';
              alert(`Erreur lors de l'upload du training book: ${errorMessage}`);
              
              event.target.value = '';
            }
          }}
        />
        <p className="mt-2 text-xs text-muted-foreground">PDF du training book de collection (optionnel, une seule fois par collection)</p>
      </CardContent>
    </Card>
  );
};

export default TrainingBookUpload;
