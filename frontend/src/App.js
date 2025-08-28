import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import PatientDashboard from './pages/PatientDashboard';
import PatientIntakeForm from './pages/PatientIntakeForm';
import SurgeDashboard from './pages/SurgeDashboard';
import { Activity, Users, TrendingUp, UserPlus } from 'lucide-react';

function App() {
  const [currentPatient, setCurrentPatient] = useState(null);

  const handlePatientSubmit = (assessmentData) => {
    setCurrentPatient(assessmentData);
    console.log('Patient assessment completed:', assessmentData);
  };

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        {/* Navigation Header */}
        <header className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <div className="flex items-center">
                <Activity className="h-8 w-8 text-blue-600 mr-3" />
                <h1 className="text-xl font-bold text-gray-900">
                  Patient Surge Management System
                </h1>
              </div>
              
              <nav className="flex space-x-4">
                <Link
                  to="/"
                  className="flex items-center px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100"
                >
                  <Users className="h-4 w-4 mr-2" />
                  Patient Queue
                </Link>
                <Link
                  to="/intake"
                  className="flex items-center px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100"
                >
                  <UserPlus className="h-4 w-4 mr-2" />
                  New Patient
                </Link>
                <Link
                  to="/surge"
                  className="flex items-center px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100"
                >
                  <TrendingUp className="h-4 w-4 mr-2" />
                  Surge Analytics
                </Link>
              </nav>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main>
          <Routes>
            <Route 
              path="/" 
              element={<PatientDashboard currentPatient={currentPatient} />} 
            />
            <Route 
              path="/intake" 
              element={<PatientIntakeForm onSubmit={handlePatientSubmit} />} 
            />
            <Route 
              path="/surge" 
              element={<SurgeDashboard />} 
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
