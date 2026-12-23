'use client';

import React, { useState } from 'react';
import './globals.css';

// SVG Icons
const LeafIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path>
    <path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path>
  </svg>
);

const SearchIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="11" cy="11" r="8"></circle>
    <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
  </svg>
);

const BellIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
    <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
  </svg>
);

const SettingsIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="12" r="3"></circle>
    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
  </svg>
);

const WifiIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M5 12.55a11 11 0 0 1 14.08 0"></path>
    <path d="M1.42 9a16 16 0 0 1 21.16 0"></path>
    <path d="M8.53 16.11a6 6 0 0 1 6.95 0"></path>
    <line x1="12" y1="20" x2="12.01" y2="20"></line>
  </svg>
);

const ArrowRightIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="5" y1="12" x2="19" y2="12"></line>
    <polyline points="12 5 19 12 12 19"></polyline>
  </svg>
);

const BeakerIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M4.5 3h15"></path>
    <path d="M6 3v16a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V3"></path>
    <path d="M6 14h12"></path>
  </svg>
);

const ThermometerIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"></path>
  </svg>
);

interface CropRecommendation {
  crop: string;
  confidence: number;
  estimated_yield_per_ha: number;
  total_production: number;
}

export default function Home() {
  const [formData, setFormData] = useState({
    N: '',
    P: '',
    K: '',
    temperature: '',
    humidity: '',
    ph: '',
    rainfall: '',
    area: '',
    season_names: '',
    soil_type: '',
    state_names: '',
    wind_speed: ''
  });
  
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<CropRecommendation[] | null>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          N: parseFloat(formData.N),
          P: parseFloat(formData.P),
          K: parseFloat(formData.K),
          temperature: parseFloat(formData.temperature),
          humidity: parseFloat(formData.humidity),
          ph: parseFloat(formData.ph),
          rainfall: parseFloat(formData.rainfall),
          area: parseFloat(formData.area),
          season_names: formData.season_names || "Kharif",
          soil_type: formData.soil_type || "Loamy",
          state_names: formData.state_names || "Maharashtra",
          wind_speed: formData.wind_speed ? parseFloat(formData.wind_speed) : 2.0,
        }),
      });
      
      const data = await response.json();
      if (response.ok) {
        setResults(data.recommendations);
      } else {
        alert('Error: ' + data.detail);
      }
    } catch (error) {
      console.error('Error fetching prediction:', error);
      alert('Failed to connect to the prediction API.');
    } finally {
      setLoading(false);
    }
  };

  const closeModal = () => setResults(null);

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo-section">
          <div className="logo-icon">
            <LeafIcon />
          </div>
          <span>AGRITECH</span>
        </div>
        
        <div className="nav-section">
          <div className="nav-label">DASHBOARD</div>
          <div className="nav-item active">NEW RECOMMENDATION</div>
        </div>
        
        <div className="sidebar-footer">
          <div className="user-avatar">
            <img src="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?q=80&w=100&auto=format&fit=crop" alt="User" style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </div>
          <div className="user-info">
            <span className="user-name">Farm Manager</span>
            <span className="user-status">SESSION ACTIVE</span>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {/* Header */}
        <header className="header">
          <div className="search-bar">
            <div className="search-icon"><SearchIcon /></div>
            <input type="text" placeholder="Search..." className="search-input" />
          </div>
          
          <div className="header-actions">
            <button className="icon-button">
              <BellIcon />
              <div className="notification-dot"></div>
            </button>
            <button className="icon-button">
              <SettingsIcon />
            </button>
          </div>
        </header>
        
        <h1 className="page-title">Crop Recommendation Model</h1>
        
        <div className="dashboard-grid">
          {/* Form Content */}
          <div className="card">
            <h2 className="form-section-title">
              <div style={{color: 'var(--primary-color)'}}><BeakerIcon /></div>
              Soil Macronutrients
            </h2>
            
            <div className="form-grid">
              <div className="input-group">
                <label className="input-label">Nitrogen (N)</label>
                <div className="input-wrapper">
                  <input type="number" name="N" value={formData.N} onChange={handleChange} className="text-input" placeholder="e.g. 90" />
                  <span className="input-suffix">ppm</span>
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Phosphorus (P)</label>
                <div className="input-wrapper">
                  <input type="number" name="P" value={formData.P} onChange={handleChange} className="text-input" placeholder="e.g. 42" />
                  <span className="input-suffix">ppm</span>
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Potassium (K)</label>
                <div className="input-wrapper">
                  <input type="number" name="K" value={formData.K} onChange={handleChange} className="text-input" placeholder="e.g. 43" />
                  <span className="input-suffix">ppm</span>
                </div>
              </div>
            </div>
            
            <div className="divider"></div>
            
            <h2 className="form-section-title">
              <div style={{color: '#92400e'}}><ThermometerIcon /></div>
              Climate & Environment
            </h2>
            
            <div className="form-grid-2">
              <div className="input-group">
                <label className="input-label">Temperature</label>
                <div className="input-wrapper">
                  <input type="number" name="temperature" value={formData.temperature} onChange={handleChange} className="text-input" placeholder="20.8" />
                  <span className="input-suffix">°C</span>
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Humidity</label>
                <div className="input-wrapper">
                  <input type="number" name="humidity" value={formData.humidity} onChange={handleChange} className="text-input" placeholder="82.0" />
                  <span className="input-suffix">%</span>
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Soil pH</label>
                <div className="input-wrapper">
                  <input type="number" name="ph" value={formData.ph} onChange={handleChange} className="text-input" placeholder="6.5" />
                  <span className="input-suffix">pH</span>
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Rainfall</label>
                <div className="input-wrapper">
                  <input type="number" name="rainfall" value={formData.rainfall} onChange={handleChange} className="text-input" placeholder="202.9" />
                  <span className="input-suffix">mm</span>
                </div>
              </div>
            </div>
            
            <div className="divider"></div>
            
            <div className="input-group" style={{marginBottom: '2rem'}}>
              <label className="input-label">Planting Area Size</label>
              <div className="input-wrapper">
                <input type="number" name="area" value={formData.area} onChange={handleChange} className="text-input" placeholder="10.5" />
                <span className="input-suffix">Hectares</span>
              </div>
            </div>

            <div className="divider"></div>
            
            <h2 className="form-section-title">
              <div style={{color: '#4b5563'}}><SettingsIcon /></div>
              Additional Information
            </h2>
            
            <div className="form-grid-2">
              <div className="input-group">
                <label className="input-label">Season</label>
                <div className="input-wrapper">
                  <input type="text" name="season_names" value={formData.season_names} onChange={handleChange} className="text-input" placeholder="e.g. Kharif" />
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Soil Type</label>
                <div className="input-wrapper">
                  <input type="text" name="soil_type" value={formData.soil_type} onChange={handleChange} className="text-input" placeholder="e.g. Loamy" />
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">State</label>
                <div className="input-wrapper">
                  <input type="text" name="state_names" value={formData.state_names} onChange={handleChange} className="text-input" placeholder="e.g. Maharashtra" />
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Wind Speed</label>
                <div className="input-wrapper">
                  <input type="number" name="wind_speed" value={formData.wind_speed} onChange={handleChange} className="text-input" placeholder="2.0" />
                  <span className="input-suffix">km/h</span>
                </div>
              </div>
            </div>
            
            <div className="divider"></div>
            
            <button 
              className="btn-primary" 
              onClick={handleSubmit} 
              disabled={loading || !formData.N || !formData.P || !formData.K || !formData.temperature || !formData.humidity || !formData.ph || !formData.rainfall || !formData.area}
            >
              <LeafIcon />
              {loading ? 'GENERATING...' : 'GENERATE RECOMMENDATION'}
            </button>
          </div>
          
          {/* Side Cards Removed */}
        </div>
      </main>

      {/* Results Modal */}
      {results && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">AI Recommendation Results</h3>
              <button className="close-btn" onClick={closeModal}>&times;</button>
            </div>
            
            <div className="result-list">
              {results.map((result, index) => (
                <div className="result-item" key={index}>
                  <div className="result-crop">
                    <span className="result-crop-icon">🌾</span>
                    <div>
                      {result.crop}
                      <div className="result-confidence">Confidence: {result.confidence}%</div>
                    </div>
                  </div>
                  <div className="result-stats">
                    <div className="result-yield">{result.total_production.toLocaleString()} kg</div>
                    <div className="result-confidence">Est. Total Yield</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
