import React, { useState, useEffect } from 'react';
import { AlertTriangle, Heart, Thermometer, Activity, Clock, User, FileText, Pill, DollarSign, CheckCircle } from 'lucide-react';
import { getPatientQueue, getSurgeStatus } from '../services/api';

const PatientDashboard = ({ currentPatient }) => {
  const [patients, setPatients] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [surgeAlert, setSurgeAlert] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  useEffect(() => {
    if (currentPatient) {
      setSelectedPatient(currentPatient);
    }
  }, [currentPatient]);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // Load patient queue and surge status
      const [patientsData, surgeData] = await Promise.all([
        getPatientQueue(),
        getSurgeStatus()
      ]);
      
      setPatients(patientsData.patients || []);
      setSurgeAlert(surgeData);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
      // Use mock data as fallback
      setPatients(mockPatients);
      setSurgeAlert(mockSurgeAlert);
    } finally {
      setLoading(false);
    }
  };

  // Mock data for development
  const mockPatients = [
    {
      patient_id: "PT_20250828_143022",
      name: "John Doe",
      age: 45,
      chief_complaint: "chest_pain_severe",
      urgency: "immediate",
      department: "emergency",
      arrival_time: "2025-08-28T14:30:00",
      wait_time_minutes: 15,
      vital_signs: {
        systolic_bp: 180,
        heart_rate: 110,
        respiratory_rate: 22,
        oxygen_saturation: 96,
        temperature: 37.2
      },
      estimated_cost: 3500,
      bed_assignment: "ICU-001",
      diagnosis: "Acute Coronary Syndrome"
    },
    {
      patient_id: "PT_20250828_143045",
      name: "Sarah Smith", 
      age: 32,
      chief_complaint: "difficulty_breathing_moderate",
      urgency: "urgent",
      department: "emergency", 
      arrival_time: "2025-08-28T14:30:45",
      wait_time_minutes: 10,
      vital_signs: {
        systolic_bp: 125,
        heart_rate: 95,
        respiratory_rate: 28,
        oxygen_saturation: 89,
        temperature: 38.5
      },
      estimated_cost: 1200,
      bed_assignment: "ER-OBS-001",
      diagnosis: "Respiratory Distress"
    },
    {
      patient_id: "PT_20250828_144120",
      name: "Michael Chen",
      age: 67,
      chief_complaint: "fever_severe",
      urgency: "semi_urgent",
      department: "emergency",
      arrival_time: "2025-08-28T14:41:20",
      wait_time_minutes: 25,
      vital_signs: {
        systolic_bp: 135,
        heart_rate: 88,
        respiratory_rate: 18,
        oxygen_saturation: 94,
        temperature: 39.1
      },
      estimated_cost: 800,
      bed_assignment: "ER-002",
      diagnosis: "Febrile Illness"
    }
  ];

  const mockSurgeAlert = {
    current_level: "alert",
    predicted_surge: {
      department: "emergency",
      expected_increase_percent: 38,
      time_window: "next 72 hours",
      primary_driver: "festival + AQI spike",
      confidence: 0.87
    }
  };

  const UrgencyBadge = ({ urgency }) => {
    const styles = {
      immediate: "bg-red-500 text-white border-red-600",
      urgent: "bg-orange-500 text-white border-orange-600", 
      semi_urgent: "bg-yellow-500 text-black border-yellow-600",
      non_urgent: "bg-blue-500 text-white border-blue-600",
      routine: "bg-green-500 text-white border-green-600"
    };
    
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-semibold border ${styles[urgency] || "bg-gray-500 text-white border-gray-600"}`}>
        {urgency?.replace('_', ' ').toUpperCase()}
      </span>
    );
  };

  const VitalSignsCard = ({ vitals }) => (
    <div className="bg-white rounded-lg shadow p-4 mb-4">
      <h3 className="text-lg font-semibold mb-3 flex items-center">
        <Activity className="mr-2 text-blue-600" size={20} />
        Vital Signs
      </h3>
      <div className="grid grid-cols-2 gap-4">
        <div className="flex items-center">
          <Heart className="mr-2 text-red-500" size={16} />
          <span className="text-sm">BP: {vitals.systolic_bp}/80 mmHg</span>
        </div>
        <div className="flex items-center">
          <Activity className="mr-2 text-blue-500" size={16} />
          <span className="text-sm">HR: {vitals.heart_rate} bpm</span>
        </div>
        <div className="flex items-center">
          <Activity className="mr-2 text-green-500" size={16} />
          <span className="text-sm">RR: {vitals.respiratory_rate}/min</span>
        </div>
        <div className="flex items-center">
          <Thermometer className="mr-2 text-orange-500" size={16} />
          <span className="text-sm">Temp: {vitals.temperature}°C</span>
        </div>
        <div className="flex items-center col-span-2">
          <Activity className="mr-2 text-purple-500" size={16} />
          <span className="text-sm">SpO2: {vitals.oxygen_saturation}%</span>
        </div>
      </div>
    </div>
  );

  const TreatmentPlan = ({ patient }) => (
    <div className="bg-white rounded-lg shadow p-4 mb-4">
      <h3 className="text-lg font-semibold mb-3 flex items-center">
        <FileText className="mr-2 text-blue-600" size={20} />
        Treatment Plan
      </h3>
      <div className="space-y-3">
        <div>
          <strong className="text-gray-700">Primary Diagnosis:</strong> 
          <span className="ml-2">{patient.diagnosis}</span>
        </div>
        <div>
          <strong className="text-gray-700">Bed Assignment:</strong> 
          <span className="ml-2">{patient.bed_assignment}</span>
        </div>
        <div className="flex items-center">
          <DollarSign className="mr-2 text-green-600" size={16} />
          <strong className="text-gray-700">Estimated Cost:</strong> 
          <span className="ml-2">${patient.estimated_cost}</span>
        </div>
      </div>
    </div>
  );

  const MedicationOrders = ({ urgency }) => (
    <div className="bg-white rounded-lg shadow p-4 mb-4">
      <h3 className="text-lg font-semibold mb-3 flex items-center">
        <Pill className="mr-2 text-blue-600" size={20} />
        Medication Orders
      </h3>
      <div className="space-y-2">
        {urgency === "immediate" && (
          <>
            <div className="p-2 bg-blue-50 rounded border-l-4 border-blue-500">
              <strong>Aspirin 325mg PO</strong> - once, STAT
            </div>
            <div className="p-2 bg-blue-50 rounded border-l-4 border-blue-500">
              <strong>Clopidogrel 600mg PO</strong> - once, STAT
            </div>
            <div className="p-2 bg-blue-50 rounded border-l-4 border-blue-500">
              <strong>Atorvastatin 80mg PO</strong> - daily
            </div>
          </>
        )}
        {urgency === "urgent" && (
          <>
            <div className="p-2 bg-orange-50 rounded border-l-4 border-orange-500">
              <strong>Albuterol 2.5mg</strong> - nebulizer, q4h
            </div>
            <div className="p-2 bg-orange-50 rounded border-l-4 border-orange-500">
              <strong>Prednisone 40mg PO</strong> - daily
            </div>
          </>
        )}
        {urgency === "semi_urgent" && (
          <div className="p-2 bg-yellow-50 rounded border-l-4 border-yellow-500">
            <strong>Acetaminophen 650mg PO</strong> - q6h prn fever
          </div>
        )}
      </div>
    </div>
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <Activity className="animate-spin h-8 w-8 text-blue-600 mx-auto mb-4" />
          <p className="text-gray-600">Loading patient data...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Surge Alert Banner */}
      {surgeAlert && surgeAlert.current_level !== "normal" && (
        <div className="mb-6 bg-orange-50 border border-orange-200 rounded-lg p-4">
          <div className="flex items-center">
            <AlertTriangle className="mr-3 text-orange-500" size={24} />
            <div>
              <h3 className="font-semibold text-orange-800">
                Surge Alert: {surgeAlert.current_level?.toUpperCase()}
              </h3>
              <p className="text-orange-700">
                {surgeAlert.predicted_surge?.primary_driver} - {surgeAlert.predicted_surge?.expected_increase_percent}% increase expected in {surgeAlert.predicted_surge?.time_window}
              </p>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Patient List */}
        <div className="lg:col-span-1">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold text-gray-900">Emergency Queue</h2>
            <span className="bg-blue-100 text-blue-800 text-sm font-medium px-2.5 py-0.5 rounded">
              {patients.length} patients
            </span>
          </div>
          
          <div className="space-y-3">
            {patients.map(patient => (
              <div 
                key={patient.patient_id}
                className={`bg-white rounded-lg shadow cursor-pointer hover:shadow-md transition-shadow p-4 border-l-4 ${selectedPatient?.patient_id === patient.patient_id ? 'ring-2 ring-blue-500 border-l-blue-500' : 'border-l-gray-300'}`}
                onClick={() => setSelectedPatient(patient)}
              >
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h3 className="font-semibold text-gray-900">{patient.name}</h3>
                    <p className="text-sm text-gray-600">Age: {patient.age}</p>
                  </div>
                  <UrgencyBadge urgency={patient.urgency} />
                </div>
                <p className="text-sm mb-2">
                  <strong>Complaint:</strong> {patient.chief_complaint?.replace('_', ' ')}
                </p>
                <div className="flex items-center justify-between text-sm text-gray-600">
                  <div className="flex items-center">
                    <Clock className="mr-1" size={14} />
                    <span>Wait: {patient.wait_time_minutes}min</span>
                  </div>
                  <span className="font-medium text-green-600">${patient.estimated_cost}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Patient Details */}
        <div className="lg:col-span-2">
          {selectedPatient ? (
            <div>
              <div className="flex justify-between items-center mb-6">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">Patient: {selectedPatient.name}</h2>
                  <p className="text-gray-600">ID: {selectedPatient.patient_id}</p>
                </div>
                <div className="flex space-x-2">
                  <button className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg flex items-center">
                    <CheckCircle className="mr-2" size={16} />
                    Approve Treatment
                  </button>
                  <button className="border border-gray-300 hover:bg-gray-50 text-gray-700 px-4 py-2 rounded-lg">
                    Request Consult
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <VitalSignsCard vitals={selectedPatient.vital_signs} />
                  <TreatmentPlan patient={selectedPatient} />
                </div>
                <div>
                  <MedicationOrders urgency={selectedPatient.urgency} />
                  
                  {/* Clinical Notes */}
                  <div className="bg-white rounded-lg shadow p-4">
                    <h3 className="text-lg font-semibold mb-3">Clinical Assessment</h3>
                    <div className="space-y-2 text-sm">
                      <p><strong>Risk Factors:</strong> Hypertension, Tachycardia</p>
                      <p><strong>Monitoring Required:</strong> Continuous cardiac monitoring, Hourly vitals</p>
                      <p><strong>Discharge Criteria:</strong> Stable vitals for 4 hours, Pain controlled</p>
                      <p><strong>Follow-up:</strong> Cardiology consultation required</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-64 bg-white rounded-lg shadow">
              <div className="text-center text-gray-500">
                <User size={48} className="mx-auto mb-4" />
                <p>Select a patient from the queue to view details</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PatientDashboard;
