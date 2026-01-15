// Shared color mapping for categories across the app
export const CATEGORY_COLORS: { [key: string]: string } = {
  'Food & Dining': '#0ea5e9',
  'Groceries': '#f59e0b',
  'Shopping': '#10b981',
  'Transportation': '#ef4444',
  'Gas & Fuel': '#8b5cf6',
  'Entertainment': '#ec4899',
  'Bills & Utilities': '#14b8a6',
  'Healthcare': '#f97316',
  'Travel': '#06b6d4',
  'Housing': '#84cc16',
  'Insurance': '#6366f1',
  'Education': '#f43f5e',
  'Personal Care': '#a855f7',
  'Subscriptions': '#0891b2',
  'Other': '#6b7280'
};

// Get color for a category
export const getCategoryColor = (category: string | null): string => {
  if (!category) return CATEGORY_COLORS['Other'];
  return CATEGORY_COLORS[category] || CATEGORY_COLORS['Other'];
};

// Get background and text color classes for TailwindCSS
export const getCategoryColorClasses = (category: string | null): string => {
  const colorMap: { [key: string]: string } = {
    'Food & Dining': 'bg-sky-100 text-sky-800 border-sky-300',
    'Groceries': 'bg-amber-100 text-amber-800 border-amber-300',
    'Shopping': 'bg-emerald-100 text-emerald-800 border-emerald-300',
    'Transportation': 'bg-red-100 text-red-800 border-red-300',
    'Gas & Fuel': 'bg-violet-100 text-violet-800 border-violet-300',
    'Entertainment': 'bg-pink-100 text-pink-800 border-pink-300',
    'Bills & Utilities': 'bg-teal-100 text-teal-800 border-teal-300',
    'Healthcare': 'bg-orange-100 text-orange-800 border-orange-300',
    'Travel': 'bg-cyan-100 text-cyan-800 border-cyan-300',
    'Housing': 'bg-lime-100 text-lime-800 border-lime-300',
    'Insurance': 'bg-indigo-100 text-indigo-800 border-indigo-300',
    'Education': 'bg-rose-100 text-rose-800 border-rose-300',
    'Personal Care': 'bg-purple-100 text-purple-800 border-purple-300',
    'Subscriptions': 'bg-cyan-100 text-cyan-800 border-cyan-300',
    'Other': 'bg-gray-100 text-gray-800 border-gray-300'
  };
  
  if (!category) return colorMap['Other'];
  return colorMap[category] || colorMap['Other'];
};
