// Subset fonts only: EN latin + Dari arabic. The full fontsource CSS
// shipped every unicode-range subset (cyrillic/greek/vietnamese/math)
// in the render-blocking stylesheet for glyphs this site never renders.
import '@fontsource/playfair-display/latin-500.css'; import '@fontsource/playfair-display/latin-700.css'; import '@fontsource/playfair-display/latin-500-italic.css'; import '@fontsource/playfair-display/latin-600-italic.css';
import '@fontsource/inter/latin-400.css'; import '@fontsource/inter/latin-600.css'; import '@fontsource/inter/latin-700.css';
import '@fontsource/noto-naskh-arabic/arabic-400.css'; import '@fontsource/noto-naskh-arabic/arabic-600.css'; import '@fontsource/noto-naskh-arabic/arabic-700.css';
import React from 'react'; import { createRoot } from 'react-dom/client';
import App from './App'; import './styles.css';
createRoot(document.getElementById('root')!).render(<React.StrictMode><App/></React.StrictMode>);
// Brief brand loader: fade only after first paint + fonts settled
// (max 700ms), so font swap / hero entrance never flash mid-load.
const dismissLoader = () => { const el = document.getElementById('wc-loader'); if (!el) return;
  el.classList.add('done'); setTimeout(() => el.remove(), 520); };
requestAnimationFrame(() => requestAnimationFrame(() => {
  const fonts = document.fonts?.ready ?? Promise.resolve();
  Promise.race([fonts, new Promise(r => setTimeout(r, 700))]).then(dismissLoader);
}));
