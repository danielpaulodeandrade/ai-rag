# Frontend — AI-RAG Enterprise

This directory contains the **React + Vite** application that serves as the user interface for the AI-RAG system.

---

## ⚡ Features

- **Modern Stack:** React 18, Vite, TailwindCSS.
- **Chat Interface:**
  - Streaming-like experience.
  - Markdown rendering (tables, code blocks).
  - Source citation display.
- **Knowledge Management:**
  - "Officialize" button to save good answers back to the documentation.
  - Settings modal to configure LLM and parameters dynamically.

---

## 🚀 Setup & Run

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

Ensure you have a `.env` file in this directory (created automatically):

```env
VITE_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

The application will be available at `http://localhost:5173`.

---

## 📂 Structure

```text
frontend/
├── src/
│   ├── components/    # UI Components (Modals, etc.)
│   ├── App.jsx        # Main Chat Logic
│   └── main.jsx       # Entrypoint
├── public/            # Static Assets
├── .env               # Environment Variables
└── vite.config.js     # Vite Configuration
```
