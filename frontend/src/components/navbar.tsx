import React from 'react';
import logoAmi from '../assets/logo-ami.png';
import logoOrigami from '../assets/logo-origami.png';
import { Button } from './ui/button';
import { LogOut } from 'lucide-react';
import { logout } from '@/lib/auth';

interface NavbarProps {
  onLogout?: () => void;
}

const Navbar: React.FC<NavbarProps> = ({ onLogout }) => {
  const handleLogout = () => {
    logout();
    if (onLogout) {
      onLogout();
    }
  };

  return (
    <>
      <nav className="flex justify-between items-center p-4">
        <a href="https://www.amiparis.com"><img src={logoAmi} alt="Ami logo" /></a>
        <div className="flex items-center gap-4">
          <img src={logoOrigami} alt="Origami logo" className="h-24" />
          <Button 
            variant="outline" 
            size="sm"
            onClick={handleLogout}
            className="flex items-center gap-2"
            title="Se déconnecter"
          >
            <LogOut className="h-4 w-4" />
            Déconnexion
          </Button>
        </div>
      </nav>
    </>
  );
};

export default Navbar; 