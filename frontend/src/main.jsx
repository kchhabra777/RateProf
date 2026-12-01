import React from 'react';
import ReactDOM from 'react-dom/client';
import { ClerkProvider } from '@clerk/clerk-react';
import App from './App.jsx';
import { AuthProvider } from './context/AuthContext.jsx';
import { ErrorBoundary } from './components/ErrorBoundary.jsx';
import { Toaster } from 'sonner';
import { SpeedInsights } from '@vercel/speed-insights/react';
import { Analytics } from '@vercel/analytics/react';
import './index.css';
import { setupServiceWorker } from './pwa';
import { useTheme } from './hooks/useTheme';

setupServiceWorker();

const PUBLISHABLE_KEY = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY || 'pk_live_Y2xlcmsucmF0ZXByb2YudGVjaCQ';

const CLERK_LOCALIZATION = {
  signIn: {
    start: {
      title: 'Sign in to RateProf',
      subtitle: 'Use your @thapar.edu account',
    },
  },
  signUp: {
    start: {
      title: 'Create your RateProf account',
      subtitle: 'Use your @thapar.edu account',
    },
  },
};

// Toasts follow the in-app theme and sit above the fixed scroll-to-top button
// (desktop: 28px + 46px; mobile: 78px + 46px above the bottom nav).
function ThemedToaster() {
  const { theme } = useTheme();
  return (
    <Toaster
      theme={theme}
      richColors
      closeButton
      position="bottom-right"
      offset={{ bottom: 90, right: 24 }}
      mobileOffset={{ bottom: 136, left: 16, right: 16 }}
    />
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <ErrorBoundary>
      <ClerkProvider publishableKey={PUBLISHABLE_KEY} localization={CLERK_LOCALIZATION}>
        <AuthProvider>
          <App />
          <ThemedToaster />
          <SpeedInsights />
          <Analytics />
        </AuthProvider>
      </ClerkProvider>
    </ErrorBoundary>
  </React.StrictMode>
);
