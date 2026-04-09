import React, { useRef } from 'react';
import style from './FileUploadPanel.module.css';

interface FileUploadPanelProps {
  onURDFLoaded: (content: string, filename: string) => void;
  onCSVLoaded: (content: string, filename: string) => void;
  urdfFilename?: string;
  csvFilename?: string;
  error?: string;
}

export const FileUploadPanel: React.FC<FileUploadPanelProps> = ({
  onURDFLoaded,
  onCSVLoaded,
  urdfFilename,
  csvFilename,
  error
}) => {
  const urdfInputRef = useRef<HTMLInputElement>(null);
  const csvInputRef = useRef<HTMLInputElement>(null);

  const handleURDFChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const content = event.target?.result as string;
      onURDFLoaded(content, file.name);
    };
    reader.readAsText(file);
  };

  const handleCSVChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const content = event.target?.result as string;
      onCSVLoaded(content, file.name);
    };
    reader.readAsText(file);
  };

  return (
    <div className={style.container}>
      <h3>Load Files</h3>

      <div className={style.uploadRow}>
        <button
          className={style.uploadButton}
          onClick={() => urdfInputRef.current?.click()}
          title="Load a URDF file"
        >
          📁 Load URDF
        </button>
        <span className={style.filename}>
          {urdfFilename ? `Loaded: ${urdfFilename}` : 'No URDF loaded'}
        </span>
        <input
          ref={urdfInputRef}
          type="file"
          accept=".urdf,.xacro"
          onChange={handleURDFChange}
          style={{ display: 'none' }}
        />
      </div>

      <div className={style.uploadRow}>
        <button
          className={style.uploadButton}
          onClick={() => csvInputRef.current?.click()}
          title="Load a CSV observation log"
        >
          📁 Load CSV
        </button>
        <span className={style.filename}>
          {csvFilename ? `Loaded: ${csvFilename}` : 'No CSV loaded'}
        </span>
        <input
          ref={csvInputRef}
          type="file"
          accept=".csv"
          onChange={handleCSVChange}
          style={{ display: 'none' }}
        />
      </div>

      {error && <div className={style.error}>{error}</div>}
    </div>
  );
};
