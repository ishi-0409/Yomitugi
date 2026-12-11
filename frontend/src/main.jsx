import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router'
import './theme.css'
import './index.css'
import App from './App.jsx'
import BookDetailPage from './BookDetailPage.jsx'
import AboutPage from './AboutPage.jsx'

// BrowserRouter で包み、URL（?q= や /books/:bookId）を画面の状態として扱えるようにする。
// / は検索トップと検索結果、/books/:bookId は本の詳細ページ、/about は「よみつぎについて」のページ。
createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/books/:bookId" element={<BookDetailPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="*" element={<App />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)
