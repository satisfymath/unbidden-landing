import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '../styles/tokens.css'
import '../styles/fonts.css'
import '../styles/base.css'
import { MinaPage } from './MinaPage'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <MinaPage />
  </StrictMode>,
)
