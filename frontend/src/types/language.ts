export interface GlossaryEntry {
    id?: string; // Optionnel car backend ne fournit pas toujours d'id
    language: string;
    category: string;
    english_version: string;
    target_version: string;
    status: 'pending' | 'approved' | 'rejected';
}

export interface LanguageRule {
    name: string;
    rules: string;
    glossary: GlossaryEntry[];
    total_terms: number;
    pending_terms: number;
    approved_terms: number;
    rejected_terms: number;
}

export interface SettingsPageProps {
    onClose?: () => void;
    onLogout?: () => void;
}