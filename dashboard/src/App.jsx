import { useState } from 'react';
import './App.css';
import UploadArea from './components/UploadArea';
import Dashboard from './components/Dashboard';

function App() {
  const [data, setData] = useState(null);
  const [fileInfo, setFileInfo] = useState(null);

  const handleDataParsed = (parsedData, fileDetails) => {
    setData(parsedData);
    setFileInfo(fileDetails);
  };

  const handleReset = () => {
    setData(null);
    setFileInfo(null);
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1 className="text-gradient">EduMetrics Pro</h1>
        <p className="subtitle">Student Academic Performance Dashboard</p>
      </header>

      <main className="app-main">
        {!data ? (
          <UploadArea onDataParsed={handleDataParsed} />
        ) : (
          <Dashboard data={data} fileInfo={fileInfo} onReset={handleReset} />
        )}
      </main>

      <footer className="app-footer">
        <p>Premium Analytics built with React & Vite</p>
      </footer>
    </div>
  );
}

export default App;
