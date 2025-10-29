import { useState, useEffect } from 'react'
import Navbar from "./components/navbar"
import DocumentInOut from "./app/main_page"
import SettingsPage from "./app/configuration_page"
import { JobProvider } from "./contexts/JobContext"
import { UploadProvider } from "./contexts/UploadContext"
import { Button } from "./components/ui/button"
import { Settings } from "lucide-react"
import Login from './components/login'
import { isAuthenticated } from './lib/auth'

function App() {
  const [showConfiguration, setShowConfiguration] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const authenticated = await isAuthenticated();
        setIsLoggedIn(authenticated);
      } catch (error) {
        setIsLoggedIn(false);
        console.error("Erreur lors de la vérification de l'authentification :", error);
      } finally {
        setIsLoading(false);
      }
    };

    checkAuth();
  }, []);

  // Afficher un loading pendant la vérification
  if (isLoading) {
    return (
      <div className="w-full min-h-screen bg-amber flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900 mx-auto mb-4"></div>
          <p>Vérification de l'authentification...</p>
        </div>
      </div>
    );
  }

  // Afficher la page de login si l'utilisateur n'est pas connecté
  if (!isLoggedIn) {
    return <Login onLogin={() => setIsLoggedIn(true)} />;
  }

  if (showConfiguration) {
    return (
      <JobProvider>
        <UploadProvider>
          <SettingsPage 
            onClose={() => setShowConfiguration(false)} 
            onLogout={() => setIsLoggedIn(false)}
          />
        </UploadProvider>
      </JobProvider>
    );
  }

  return (
    <JobProvider>
      <UploadProvider>
        <div className='w-full flex justify-center bg-amber min-h-screen'>
          <div className='w-4/5'>
           <Navbar onLogout={() => setIsLoggedIn(false)} />
           <div className="flex justify-end p-4">
              <Button 
                variant="outline" 
                size="icon"
                onClick={() => setShowConfiguration(true)}
                className='rounded-full shadow-md'
                title="Configuration"
              >
                <Settings className='h-4 w-4' />
              </Button>
            </div>
           <DocumentInOut />
          </div>
        </div>
      </UploadProvider>
    </JobProvider>
  )
}

export default App