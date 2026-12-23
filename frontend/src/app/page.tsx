"use client";

import React, { useState } from "react";
import "./globals.css";

// SVG Icons
const LeafIcon = () => (
  <svg
    width="18"
    height="18"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path>
    <path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path>
  </svg>
);

const SearchIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <circle cx="11" cy="11" r="8"></circle>
    <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
  </svg>
);

const BellIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
    <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
  </svg>
);

const SettingsIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <circle cx="12" cy="12" r="3"></circle>
    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
  </svg>
);

const WifiIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M5 12.55a11 11 0 0 1 14.08 0"></path>
    <path d="M1.42 9a16 16 0 0 1 21.16 0"></path>
    <path d="M8.53 16.11a6 6 0 0 1 6.95 0"></path>
    <line x1="12" y1="20" x2="12.01" y2="20"></line>
  </svg>
);

const ArrowRightIcon = () => (
  <svg
    width="14"
    height="14"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <line x1="5" y1="12" x2="19" y2="12"></line>
    <polyline points="12 5 19 12 12 19"></polyline>
  </svg>
);

const BeakerIcon = () => (
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M4.5 3h15"></path>
    <path d="M6 3v16a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V3"></path>
    <path d="M6 14h12"></path>
  </svg>
);

const ThermometerIcon = () => (
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"></path>
  </svg>
);

const MapIcon = () => (
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"></polygon>
    <line x1="9" y1="3" x2="9" y2="21"></line>
    <line x1="15" y1="3" x2="15" y2="21"></line>
  </svg>
);

const CloudRainIcon = () => (
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"></path>
    <path d="M16 14v6"></path>
    <path d="M8 14v6"></path>
    <path d="M12 16v6"></path>
  </svg>
);

const ChevronRightIcon = () => (
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <polyline points="9 18 15 12 9 6"></polyline>
  </svg>
);

const SidebarToggleIcon = () => (
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
    <line x1="9" y1="3" x2="9" y2="21"></line>
  </svg>
);

const EditIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
    <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
  </svg>
);

const RefreshIcon = () => (
  <svg
    width="18"
    height="18"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path>
    <path d="M3 3v5h5"></path>
  </svg>
);

const DownloadIcon = () => (
  <svg
    width="18"
    height="18"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
    <polyline points="7 10 12 15 17 10"></polyline>
    <line x1="12" y1="15" x2="12" y2="3"></line>
  </svg>
);

const RibbonIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <circle cx="12" cy="8" r="7"></circle>
    <polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline>
  </svg>
);

const HistoryIcon = () => (
  <svg
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <circle cx="12" cy="12" r="10"></circle>
    <polyline points="12 6 12 12 16 14"></polyline>
  </svg>
);

export default function Home() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isLogoHovered, setIsLogoHovered] = useState(false);
  const [formData, setFormData] = useState({
    N: "",
    P: "",
    K: "",
    temperature: "",
    humidity: "",
    ph: "",
    rainfall: "",
    area: "",
    season_names: "",
    soil_type: "",
    state_names: "",
    wind_speed: "",
  });

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<any>(null);

  const [history, setHistory] = useState<any[]>([]);
  const [activeHistoryId, setActiveHistoryId] = useState<number | null>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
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
          wind_speed: formData.wind_speed
            ? parseFloat(formData.wind_speed)
            : 2.0,
        }),
      });

      const data = await response.json();
      if (response.ok) {
        setResults(data.recommendations);

        const newHistoryItem = {
          id: Date.now(),
          timestamp: new Date().toLocaleString("th-TH", {
            day: "2-digit",
            month: "short",
            hour: "2-digit",
            minute: "2-digit",
          }),
          formData: { ...formData },
          results: data.recommendations,
        };
        setHistory((prev) => [newHistoryItem, ...prev]);
        setActiveHistoryId(newHistoryItem.id);
      } else {
        alert("Error: " + data.detail);
      }
    } catch (error) {
      console.error("Error fetching prediction:", error);
      alert("Failed to connect to the prediction API.");
    } finally {
      setLoading(false);
    }
  };

  const closeModal = () => setResults(null);

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className={`sidebar ${isSidebarOpen ? "" : "collapsed"}`}>
        <div
          className="logo-section"
          style={{
            display: "flex",
            justifyContent: isSidebarOpen ? "space-between" : "center",
            alignItems: "center",
            width: "100%",
            marginBottom: "2rem",
          }}
        >
          {isSidebarOpen ? (
            <>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "0.75rem",
                }}
              >
                <div className="logo-icon">
                  <LeafIcon />
                </div>
              </div>
              <button
                onClick={() => setIsSidebarOpen(false)}
                className="toggle-btn"
                style={{ cursor: "w-resize" }}
              >
                <SidebarToggleIcon />
              </button>
            </>
          ) : (
            <button
              onClick={() => setIsSidebarOpen(true)}
              onMouseEnter={() => setIsLogoHovered(true)}
              onMouseLeave={() => setIsLogoHovered(false)}
              className="toggle-btn"
              style={{ padding: "0.25rem", cursor: "e-resize" }}
            >
              <div
                className="logo-icon"
                style={{
                  color: isLogoHovered
                    ? "var(--text-main)"
                    : "var(--primary-color)",
                }}
              >
                {isLogoHovered ? <SidebarToggleIcon /> : <LeafIcon />}
              </div>
            </button>
          )}
        </div>

        <div className="nav-section">
          <div
            className={`nav-item ${!activeHistoryId ? "active" : ""}`}
            onClick={() => {
              setResults(null);
              setActiveHistoryId(null);
              setFormData({
                N: "",
                P: "",
                K: "",
                temperature: "",
                humidity: "",
                ph: "",
                rainfall: "",
                area: "",
                season_names: "",
                soil_type: "",
                state_names: "",
                wind_speed: "",
              });
            }}
            style={{
              display: "flex",
              alignItems: "center",
              gap: "0.75rem",
              justifyContent: isSidebarOpen ? "flex-start" : "center",
              padding: isSidebarOpen ? "0.875rem 1rem" : "0.875rem 0",
              cursor: "pointer",
            }}
          >
            <EditIcon />
            <span
              style={{
                display: isSidebarOpen ? "block" : "none",
                whiteSpace: "nowrap",
              }}
            >
              NEW RECOMMENDATION
            </span>
          </div>

          {history.length > 0 && (
            <div
              style={{
                marginTop: "1.5rem",
                display: "flex",
                flexDirection: "column",
                gap: "0.25rem",
              }}
            >
              {isSidebarOpen && (
                <div
                  style={{
                    padding: "0 1rem",
                    fontSize: "0.75rem",
                    fontWeight: 600,
                    color: "var(--text-muted)",
                    marginBottom: "0.5rem",
                    textTransform: "uppercase",
                    letterSpacing: "0.05em",
                  }}
                >
                  Recent Analysis
                </div>
              )}

              {history.map((item) => (
                <div
                  key={item.id}
                  className={`nav-item ${activeHistoryId === item.id ? "active" : ""}`}
                  onClick={() => {
                    setFormData(item.formData);
                    setResults(item.results);
                    setActiveHistoryId(item.id);
                  }}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "0.75rem",
                    justifyContent: isSidebarOpen ? "flex-start" : "center",
                    padding: isSidebarOpen ? "0.625rem 1rem" : "0.625rem 0",
                    cursor: "pointer",
                  }}
                >
                  <HistoryIcon />
                  <span
                    style={{
                      display: isSidebarOpen ? "block" : "none",
                      whiteSpace: "nowrap",
                      fontSize: "0.875rem",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                    }}
                    title={`${item.formData.area} ha • ${item.timestamp}`}
                  >
                    {item.formData.area} ha • {item.timestamp}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div
          style={{
            marginTop: "auto",
            borderTop: "1px solid var(--border-color)",
            paddingTop: "1.5rem",
            display: "flex",
            flexDirection: "column",
            gap: "1rem",
          }}
        >
          <div
            className="nav-item"
            style={{
              display: "flex",
              alignItems: "center",
              gap: "0.75rem",
              paddingLeft: isSidebarOpen ? "0.5rem" : "0",
              justifyContent: isSidebarOpen ? "flex-start" : "center",
              color: "var(--text-muted)",
            }}
          >
            <SettingsIcon />
            <span
              style={{
                fontWeight: 600,
                fontSize: "0.875rem",
                display: isSidebarOpen ? "block" : "none",
              }}
            >
              ตั้งค่าระบบ
            </span>
          </div>
        </div>
      </aside>

      {/* Right Content Area */}
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          height: "100vh",
          overflowY: "auto",
        }}
      >
        <div
          style={{
            padding: "2.15rem 2rem 2.5rem",
            display: "flex",
            alignItems: "center",
            position: "sticky",
            top: 0,
            background:
              "linear-gradient(to bottom, #f7f9f7 60%, rgba(247, 249, 247, 0) 100%)",
            zIndex: 10,
            pointerEvents: "none",
          }}
        >
          <h1
            style={{
              fontSize: "1.25rem",
              fontWeight: 700,
              color: "#1a451aff",
              letterSpacing: "1px",
              margin: 0,
              pointerEvents: "auto",
              lineHeight: 1.5,
            }}
          >
            CROPPY🌱
          </h1>
        </div>

        {/* Main Content */}
        <main className="main-content" style={{ width: "100%" }}>
          <div className="dashboard-grid">
            {results ? (
              <div className="results-container">
                <div className="results-header">
                  <div>
                    <h2 className="results-title">
                      ผลการวิเคราะห์พื้นที่ของคุณ
                    </h2>
                    <p className="results-subtitle">
                      นี่คือคำแนะนำที่ดีที่สุดจาก AI ของเรา
                    </p>
                  </div>
                  <div className="results-actions">
                    <button
                      className="btn-outline"
                      onClick={() => setResults(null)}
                    >
                      <RefreshIcon /> วิเคราะห์ใหม่
                    </button>
                  </div>
                </div>

                {results.length > 0 && (
                  <div className="rank1-card">
                    <div className="rank1-info">
                      <div className="rank1-badge">
                        <RibbonIcon /> เหมาะสมที่สุดอันดับ 1
                      </div>
                      <h1 className="rank1-crop">{results[0].crop}</h1>
                      <p className="rank1-yield">
                        คาดการณ์ผลผลิตรวม:{" "}
                        {results[0].total_production.toLocaleString()} kg
                      </p>
                    </div>
                    <div className="rank1-score-box">
                      <div className="score-label">ความเหมาะสม</div>
                      <div className="score-value">
                        {results[0].confidence}%
                      </div>
                    </div>
                  </div>
                )}

                {results.length > 1 && (
                  <div className="other-ranks-grid">
                    {results.slice(1, 3).map((result: any, index: number) => (
                      <div className="rank-card" key={index}>
                        <div className="rank-card-left">
                          <div className="rank-number">#{index + 2}</div>
                          <div className="rank-details">
                            <h3 className="rank-crop">{result.crop}</h3>
                            <p className="rank-yield">
                              คาดการณ์ผลผลิตรวม:{" "}
                              {result.total_production.toLocaleString()} kg
                            </p>
                          </div>
                        </div>
                        <div className="rank-score">{result.confidence}%</div>
                      </div>
                    ))}
                  </div>
                )}
                {/* Input Summary */}
                <div className="input-summary-card">
                  <h3 className="input-summary-title">
                    ข้อมูลที่คุณระบุสำหรับการวิเคราะห์
                  </h3>
                  <div className="input-summary-grid">
                    <div className="summary-item">
                      <span className="summary-label">ไนโตรเจน (N):</span>
                      <span className="summary-value">{formData.N} ppm</span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ฟอสฟอรัส (P):</span>
                      <span className="summary-value">{formData.P} ppm</span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">โพแทสเซียม (K):</span>
                      <span className="summary-value">{formData.K} ppm</span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">อุณหภูมิ:</span>
                      <span className="summary-value">
                        {formData.temperature} °C
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ความชื้น:</span>
                      <span className="summary-value">
                        {formData.humidity}%
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ค่า pH:</span>
                      <span className="summary-value">{formData.ph}</span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ปริมาณน้ำฝน:</span>
                      <span className="summary-value">
                        {formData.rainfall} mm
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">พื้นที่:</span>
                      <span className="summary-value">
                        {formData.area} Hectares
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ดิน:</span>
                      <span className="summary-value">
                        {formData.soil_type || "-"}
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ฤดูกาล:</span>
                      <span className="summary-value">
                        {formData.season_names || "-"}
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">รัฐ:</span>
                      <span className="summary-value">
                        {formData.state_names || "-"}
                      </span>
                    </div>
                    <div className="summary-item">
                      <span className="summary-label">ลม:</span>
                      <span className="summary-value">
                        {formData.wind_speed
                          ? `${formData.wind_speed} km/h`
                          : "-"}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="crop-form-container">
                <div className="crop-form-header">
                  <h2 className="crop-form-title">ข้อมูลพื้นที่เกษตรของคุณ</h2>
                  <p className="crop-form-subtitle">
                    กรุณากรอกข้อมูลให้ครบถ้วนเพื่อให้ AI วิเคราะห์ได้อย่างแม่นยำ
                  </p>
                </div>

                <div className="crop-form-body">
                  {/* Card 1: Area & Soil */}
                  <div className="crop-form-card">
                    <div className="crop-form-card-title">
                      <MapIcon /> พื้นที่และลักษณะดิน
                    </div>
                    <div className="crop-form-row">
                      <div className="input-group">
                        <label className="input-label">ขนาดพื้นที่</label>
                        <div
                          className="input-wrapper"
                          style={{ display: "flex", gap: "0.5rem" }}
                        >
                          <input
                            type="number"
                            name="area"
                            value={formData.area}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="เช่น 10"
                          />
                          <select
                            className="text-input"
                            style={{ width: "100px" }}
                            disabled
                          >
                            <option>Hectares</option>
                          </select>
                        </div>
                      </div>

                      <div className="input-group">
                        <label className="input-label">
                          ชนิดของดิน (Soil Type)
                        </label>
                        <input
                          type="text"
                          name="soil_type"
                          value={formData.soil_type}
                          onChange={handleChange}
                          className="text-input"
                          placeholder="e.g. Loamy"
                        />
                      </div>

                      <div
                        className="input-group"
                        style={{ gridColumn: "1 / -1" }}
                      >
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "0.5rem",
                          }}
                        >
                          <label className="input-label">
                            ค่าความเป็นกรด-ด่าง (pH)
                          </label>
                          <input
                            type="number"
                            name="ph"
                            min="0"
                            max="14"
                            step="0.1"
                            value={formData.ph}
                            onChange={handleChange}
                            className="text-input"
                            style={{
                              width: "80px",
                              padding: "0.25rem 0.5rem",
                              textAlign: "right",
                              fontWeight: "bold",
                              color: "#16a34a",
                            }}
                          />
                        </div>
                        <input
                          type="range"
                          name="ph"
                          min="0"
                          max="14"
                          step="0.1"
                          value={formData.ph}
                          onChange={handleChange}
                          className="ph-slider"
                        />
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            fontSize: "0.75rem",
                            color: "#6b7280",
                            marginTop: "0.25rem",
                          }}
                        >
                          <span>กรด (0)</span>
                          <span>กลาง (7)</span>
                          <span>ด่าง (14)</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Card 2: Nutrients */}
                  <div className="crop-form-card">
                    <div className="crop-form-card-title">
                      <BeakerIcon /> ธาตุอาหารในดิน (NPK)
                    </div>
                    <div
                      className="crop-form-row"
                      style={{ gridTemplateColumns: "repeat(3, 1fr)" }}
                    >
                      <div className="input-group">
                        <label className="input-label">ไนโตรเจน (N)</label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="N"
                            value={formData.N}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="0"
                          />
                          <span className="input-suffix">ppm</span>
                        </div>
                      </div>
                      <div className="input-group">
                        <label className="input-label">ฟอสฟอรัส (P)</label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="P"
                            value={formData.P}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="0"
                          />
                          <span className="input-suffix">ppm</span>
                        </div>
                      </div>
                      <div className="input-group">
                        <label className="input-label">โพแทสเซียม (K)</label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="K"
                            value={formData.K}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="0"
                          />
                          <span className="input-suffix">ppm</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Card 3: Climate */}
                  <div className="crop-form-card">
                    <div className="crop-form-card-title">
                      <CloudRainIcon /> สภาพภูมิอากาศ
                    </div>
                    <div
                      className="crop-form-row"
                      style={{ gridTemplateColumns: "repeat(3, 1fr)" }}
                    >
                      <div className="input-group">
                        <label className="input-label">
                          ความชื้นในดิน (Humidity)
                        </label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="humidity"
                            value={formData.humidity}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="0"
                          />
                          <span className="input-suffix">%</span>
                        </div>
                      </div>
                      <div className="input-group">
                        <label className="input-label">
                          อุณหภูมิเฉลี่ย (Temperature)
                        </label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="temperature"
                            value={formData.temperature}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="0"
                          />
                          <span className="input-suffix">°C</span>
                        </div>
                      </div>
                      <div className="input-group">
                        <label className="input-label">
                          ปริมาณน้ำฝน (Rainfall)
                        </label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="rainfall"
                            value={formData.rainfall}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="0"
                          />
                          <span className="input-suffix">mm</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Card 4: Additional Information (from spare) */}
                  <div className="crop-form-card">
                    <div className="crop-form-card-title">
                      <SettingsIcon /> ข้อมูลเพิ่มเติม (Additional Information)
                    </div>
                    <div className="crop-form-row">
                      <div className="input-group">
                        <label className="input-label">ฤดูกาล (Season)</label>
                        <input
                          type="text"
                          name="season_names"
                          value={formData.season_names}
                          onChange={handleChange}
                          className="text-input"
                          placeholder="e.g. Kharif"
                        />
                      </div>
                      <div className="input-group">
                        <label className="input-label">รัฐ (State)</label>
                        <input
                          type="text"
                          name="state_names"
                          value={formData.state_names}
                          onChange={handleChange}
                          className="text-input"
                          placeholder="e.g. Maharashtra"
                        />
                      </div>
                      <div className="input-group">
                        <label className="input-label">
                          ความเร็วลม (Wind Speed)
                        </label>
                        <div className="input-wrapper">
                          <input
                            type="number"
                            name="wind_speed"
                            value={formData.wind_speed}
                            onChange={handleChange}
                            className="text-input"
                            placeholder="2.0"
                          />
                          <span className="input-suffix">km/h</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div
                    style={{
                      paddingTop: "1rem",
                      display: "flex",
                      justifyContent: "center",
                    }}
                  >
                    <button
                      className="btn-analyze"
                      onClick={handleSubmit}
                      disabled={
                        loading ||
                        !formData.N ||
                        !formData.P ||
                        !formData.K ||
                        !formData.temperature ||
                        !formData.humidity ||
                        !formData.ph ||
                        !formData.rainfall ||
                        !formData.area
                      }
                    >
                      {loading
                        ? "กำลังวิเคราะห์ข้อมูล..."
                        : "เริ่มวิเคราะห์พื้นที่ของคุณ"}
                      {!loading && <ChevronRightIcon />}
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Side Cards Removed */}
          </div>
        </main>
      </div>
    </div>
  );
}
