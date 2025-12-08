// App.js
import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import LandingPage from "./pages/LandingPage";
import ResultsPage from "./pages/ResultsPage";
import "./App.css";
import logo from "./assets/Logo.png"; 

function App() {
  return (
    <Router>
      {/* NAVBAR */}
      <nav className="navbar">
        <div className="nav-left">
  <img src={logo} alt="ResuFit Logo" className="nav-logo" />
        </div>

        <div className="nav-right">
          <span className="nav-item">Home</span>
          <span className="nav-item">How it works</span>
          <span className="nav-item">Pricing</span>
          <span className="nav-item">Contact</span>
        </div>
      </nav>

      {/* ROUTES */}
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/results" element={<ResultsPage />} />
      </Routes>
    </Router>
  );
}

export default App;
