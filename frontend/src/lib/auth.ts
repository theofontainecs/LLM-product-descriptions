// Utilise l'URL relative pour que nginx puisse faire le proxy
const VITE_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

export const login = async (password: string) => {
    const response = await fetch(`${VITE_API_BASE_URL}/api/login`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ password }),
    });

    if (!response.ok) {
        throw new Error('Login failed');
    }

    const data = await response.json();
    localStorage.setItem('token', data.access_token);
    return data;
};

export const isAuthenticated = async () => {
    const token = localStorage.getItem('token');
    if (!token) {
        return false;
    }

    try {
        // Vérifier que le token est valide côté backend
        const response = await fetch(`${VITE_API_BASE_URL}/api/verify-token`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`,
            },
        });

        if (!response.ok) {
            // Token invalide, le supprimer
            localStorage.removeItem('token');
            return false;
        }

        return true;
    } catch (error) {
        // Erreur de connexion ou token invalide
        localStorage.removeItem('token');
        console.error('Erreur lors de la vérification du token:', error);
        return false;
    }
};

export const logout = () => {
    localStorage.removeItem('token');
};
