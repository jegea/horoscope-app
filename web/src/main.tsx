import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <html lang="en">
    <head>
      <meta charSet="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>Twelve: Your Daily Horoscope</title>
    </head>
    <body>
      <div id="root">
      <StrictMode>
        <App />
      </StrictMode>
      </div>
    </body>
  </html>
)
