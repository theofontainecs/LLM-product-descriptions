import React from "react";
import { Input } from "@/components/ui/input";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

const PackshotUpload: React.FC = () => {
  const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    const formData = new FormData();
    // Ajoute tous les fichiers sélectionnés (images)
    for (let i = 0; i < files.length; i++) {
      formData.append('files', files[i]);
    }

    try {
      const res = await fetch(`${VITE_API_BASE_URL}/api/upload-packshots`, {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) throw new Error(`Erreur ${res.status}`);
      const data = await res.json();
      alert(`Packshots uploadés (${data.uploaded_count} fichiers)`);
    } catch (error) {
      alert('Erreur lors de l\'upload des packshots');
      console.error('Erreur upload packshots:', error);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Upload Packshots (images)</CardTitle>
      </CardHeader>
      <CardContent>
        <Input
          type='file'
          accept='.png,.jpg,.jpeg'
          multiple
          {...({
            webkitdirectory: "true",
            directory: "true"
          } as React.InputHTMLAttributes<HTMLInputElement>)}
          onChange={handleUpload}
        />
        <p className="mt-2 text-xs text-muted-foreground">
          Upload des images packshot (.png, .jpg, .jpeg). Sélectionnez plusieurs fichiers si besoin.
        </p>
      </CardContent>
    </Card>
  );
};

export default PackshotUpload;
