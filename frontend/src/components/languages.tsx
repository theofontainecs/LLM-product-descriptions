"use client"

import React, { useState } from 'react';
import { Settings} from "lucide-react"
import { Button } from "@/components/ui/button";

const Languages: React.FC = () => {
  const [showSettings, setShowSettings] = useState(false);
  
  const handleSettingsClick = () => {
    setShowSettings(true);
  };

  const handleCloseSettings = () => {
    setShowSettings(false);
  };
  
  if (showSettings) {
    const SettingsPage = React.lazy(() => import('../app/configuration_page'));
  
  return (
        <React.Suspense fallback={<div>Chargement...</div>}>
          <SettingsPage onClose={handleCloseSettings} />
        </React.Suspense>
      );
    }

  return (
    <div className='relative h-16'>
      {/* Settings Icon */}
      <div className='absolute top-4 right-4 z-10'>
        <Button 
          variant="outline" 
          size="icon"
          onClick={handleSettingsClick}
          className='rounded-full shadow-md'
          title="Configuration"
        >
          <Settings className='h-4 w-4' />
        </Button>
      </div>
    </div>
  );
};

export default Languages; 