import { useSyncExternalStore } from 'react';

// Theme state is shared across every useTheme() caller. index.html applies the
// saved (or OS-preferred) theme to <html data-theme> before first paint, so we
// read the initial value from there to stay in sync with it.
const STORAGE_KEY = 'campus_theme';
const THEME_COLORS = { light: '#f8fafc', dark: '#000000' };

function readInitialTheme() {
  if (typeof document !== 'undefined') {
    const attr = document.documentElement.getAttribute('data-theme');
    if (attr === 'dark' || attr === 'light') return attr;
  }
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === 'dark' || saved === 'light') return saved;
  } catch (e) { /* storage unavailable */ }
  try {
    if (window.matchMedia('(prefers-color-scheme: dark)').matches) return 'dark';
  } catch (e) { /* matchMedia unavailable */ }
  return 'light';
}

let currentTheme = readInitialTheme();
const listeners = new Set();

function applyTheme(theme) {
  if (typeof document === 'undefined') return;
  document.documentElement.setAttribute('data-theme', theme);
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', THEME_COLORS[theme] || THEME_COLORS.light);
}

// Apply once at module load so screens without the Navbar (auth, onboarding,
// suspended, loading) also get the correct theme.
applyTheme(currentTheme);

function setTheme(next) {
  if (next === currentTheme) return;
  currentTheme = next;
  applyTheme(next);
  try {
    localStorage.setItem(STORAGE_KEY, next);
  } catch (e) { /* storage unavailable */ }
  listeners.forEach(l => l());
}

function subscribe(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

const getSnapshot = () => currentTheme;

export function useTheme() {
  const theme = useSyncExternalStore(subscribe, getSnapshot, getSnapshot);
  const toggleTheme = () => setTheme(currentTheme === 'dark' ? 'light' : 'dark');
  return { theme, toggleTheme };
}
