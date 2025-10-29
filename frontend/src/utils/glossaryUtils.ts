import type { GlossaryEntry } from '../types/language';


export const getSortedGlossary = (glossary: GlossaryEntry[]): GlossaryEntry[] => {
    // Sort the glossary entries by status
  return [...glossary].sort((a, b) => {
    const statusOrder = { pending: 0, approved: 1, rejected: 2 };
    return statusOrder[a.status] - statusOrder[b.status];
  });
};


export const getStatusColor = (status: string): string => {
  switch (status) {
    case 'approved':
      return 'text-green-600 bg-green-100';
    case 'rejected':
      return 'text-red-600 bg-red-100';
    case 'pending':
      return 'text-yellow-600 bg-yellow-100';
    default:
      return 'text-gray-600 bg-gray-100';
  }
};

export const getStatusText = (status: string): string => {
  switch (status) {
    case 'approved':
      return 'Approuvé';
    case 'rejected':
      return 'Rejeté';
    case 'pending':
      return 'En attente';
    default:
      return 'Inconnu';
  }
};