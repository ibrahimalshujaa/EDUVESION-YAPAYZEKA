import { useState, useRef } from 'react';
import Papa from 'papaparse';
import { UploadCloud, FileSpreadsheet, AlertCircle } from 'lucide-react';
import './UploadArea.css';

const UploadArea = ({ onDataParsed }) => {
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const processFile = (file) => {
    if (!file) return;

    // Currently only supporting CSV for data visualization demo
    // Excel/PDF could be added with their respective libraries
    if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
      setError('Please upload a CSV file corresponding to the Student Performance dataset.');
      return;
    }

    setError(null);
    setIsLoading(true);

    Papa.parse(file, {
      header: true,
      dynamicTyping: true,
      skipEmptyLines: true,
      complete: (results) => {
        setIsLoading(false);
        if (results.data && results.data.length > 0) {
          onDataParsed(results.data, { name: file.name, size: file.size });
        } else {
          setError('The uploaded CSV file appears to be empty or invalid.');
        }
      },
      error: (err) => {
        setIsLoading(false);
        setError(`Error parsing file: ${err.message}`);
      }
    });
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      processFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      processFile(e.target.files[0]);
    }
  };

  return (
    <div className="upload-container">
      <div 
        className={`glass-panel upload-zone ${isDragging ? 'dragging' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input 
          type="file" 
          ref={fileInputRef} 
          onChange={handleFileChange} 
          accept=".csv"
          className="hidden-input"
        />
        
        <div className="upload-content">
          <div className="icon-pulse">
            <UploadCloud size={64} className="upload-icon" />
          </div>
          <h2>Upload your Dataset</h2>
          <p className="upload-subtitle">Drag and drop your CSV file here, or click to browse</p>
          
          <div className="file-types">
            <span className="badge"><FileSpreadsheet size={16} /> CSV Supported</span>
          </div>

          {isLoading && (
            <div className="loader">Processing data...</div>
          )}
        </div>
      </div>

      {error && (
        <div className="error-card glass-panel">
          <AlertCircle size={24} className="error-icon" />
          <p>{error}</p>
        </div>
      )}
    </div>
  );
};

export default UploadArea;
