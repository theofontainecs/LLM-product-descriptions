import { useState } from 'react';
import { Button } from './ui/button';
import { login } from '@/lib/auth';

export default function Login({ onLogin }: { onLogin: () => void }) {
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await login(password);
            onLogin();
        } catch (error) {
            setError('Mot de passe incorrect');
            console.error('Erreur de connexion:', error);
        }
    };

    return (
        <div className="flex min-h-screen items-center justify-center">
            <form onSubmit={handleSubmit} className="space-y-4 w-[300px]">
                <h1 className="text-2xl font-bold text-center">Connexion</h1>
                <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full p-2 border rounded"
                    placeholder="Mot de passe"
                />
                {error && <p className="text-red-500 text-sm">{error}</p>}
                <Button type="submit" className="w-full">
                    Se connecter
                </Button>
            </form>
        </div>
    );
}
