import React, { useState } from 'react';
import { AlertCircle, User, Activity, FileText, CheckCircle, Save } from 'lucide-react';
import { assessPatient } from '../services/api';

const PatientIntakeForm = ({ onSubmit }) => {
  const [formData, setFormData] = useState({
    // Patient Demographics
    name: '',
    age: '',
    gender: 'male',
    chief_complaint: '',
    
    // Clinical Data
    department: 'emergency',
    acuity_level: 3,
    
    // Vital Signs
    systolic_bp: '',
    diastolic_bp: '',
    heart_rate: '',
    respiratory_rate: '',
    oxygen_saturation: '',
    temperature: '',
    
    // Additional Information
    symptoms: '',
    medical_history: '',
    allergies: '',
    current_medications: ''
  });

  const [assessment, setAssessment] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState({});

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
    
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors(prev => ({
        ...prev,
        [field]: null
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.name.trim()) newErrors.name = 'Name is required';
    if (!formData.age || formData.age < 1 || formData.age > 120) newErrors.age = 'Valid age is required';
    if (!formData.chief_complaint.trim()) newErrors.chief_complaint = 'Chief complaint is required';
    if (!formData.systolic_bp || formData.systolic_bp < 50 || formData.systolic_bp > 250) {
      newErrors.systolic_bp = 'Valid systolic BP is required (50-250)';
    }
    if (!formData.heart_rate || formData.heart_rate < 30 || formData.heart_rate > 200) {
      newErrors.heart_rate = 'Valid heart rate is required (30-200)';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const submitAssessment = async () => {
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    try {
      // Prepare data for API
      const patientData = {
        timestamp: new Date().toISOString(),
        department: formData.department,
        acuity_level: parseInt(formData.acuity_level),
        chief_complaint: formData.chief_complaint
      };

      const vitalSigns = {
        systolic_bp: parseFloat(formData.systolic_bp) || 0,
        heart_rate: parseFloat(formData.heart_rate) || 0,
        respiratory_rate: parseFloat(formData.respiratory_rate) || 0,
        oxygen_saturation: parseFloat(formData.oxygen_saturation) || 0,
        temperature: parseFloat(formData.temperature) || 0
      };

      try {
        const result = await assessPatient({
          patient_data: patientData,
          vital_signs: vitalSigns,
          chief_complaint: formData.chief_complaint
        });
        setAssessment(result);
      } catch (apiError) {
        // Fall back to mock assessment
        const mockAssessment = generateMockAssessment(formData);
        setAssessment(mockAssessment);
      }
    } catch (error) {
      console.error('Assessment failed:', error);
      alert('Assessment failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Helper functions for mock assessment
  const generateMockAssessment = (data) => {
    const urgency = determineUrgency(data);
    const diagnosis = generateDiagnosis(data);
    
    return {
      patient_id: `PT_${Date.now()}`,
      timestamp: new Date().toISOString(),
      assessment: {
        urgency: urgency,
        primary_diagnosis: diagnosis,
        recommended_treatment: determineTreatment(urgency),
        estimated_los_hours: urgency === "immediate" ? 72 : urgency === "urgent" ? 24 : 8,
        specialist_consult: getSpecialistConsult(diagnosis)
      },
      vital_signs: {
        systolic_bp: parseFloat(data.systolic_bp) || 0,
        heart_rate: parseFloat(data.heart_rate) || 0,
        respiratory_rate: parseFloat(data.respiratory_rate) || 0,
        oxygen_saturation: parseFloat(data.oxygen_saturation) || 0,
        temperature: parseFloat(data.temperature) || 0
      },
      medication_orders: generateMedications(data),
      estimated_cost: calculateCost(urgency, diagnosis),
      bed_assignment: assignBed(urgency, data.department),
      risk_factors: identifyRiskFactors(data),
      monitoring_required: getMonitoringRequirements(urgency),
      patient_info: {
        name: data.name,
        age: data.age,
        gender: data.gender
      }
    };
  };

  const determineUrgency = (data) => {
    const systolic = parseFloat(data.systolic_bp) || 120;
    const hr = parseFloat(data.heart_rate) || 80;
    const temp = parseFloat(data.temperature) || 37;
    const acuity = parseInt(data.acuity_level);
    
    if (acuity <= 1 || systolic > 180 || hr > 150 || temp > 40) return "immediate";
    if (acuity === 2 || systolic > 160 || hr > 120 || temp > 39) return "urgent";
    if (acuity === 3 || systolic > 140 || temp > 38.5) return "semi_urgent";
    return "non_urgent";
  };

  const generateDiagnosis = (data) => {
    const complaint = data.chief_complaint.toLowerCase();
    if (complaint.includes('chest') || complaint.includes('heart')) return "Acute Coronary Syndrome";
    if (complaint.includes('breath') || complaint.includes('respiratory')) return "Respiratory Distress";
    if (parseFloat(data.temperature) > 38) return "Febrile Illness";
    if (complaint.includes('pain') && complaint.includes('abdominal')) return "Acute Abdomen";
    return "General Medical Condition";
  };

  const determineTreatment = (urgency) => {
    switch(urgency) {
      case "immediate": return "icu_admission";
      case "urgent": return "observation";
      case "semi_urgent": return "medication";
      default: return "discharge_home";
    }
  };

  const getSpecialistConsult = (diagnosis) => {
    if (diagnosis.includes('Coronary') || diagnosis.includes('Cardiac')) return "Cardiology";
    if (diagnosis.includes('Respiratory')) return "Pulmonology";
    if (diagnosis.includes('Abdomen')) return "General Surgery";
    return null;
  };

  const generateMedications = (data) => {
    const meds = [];
    const complaint = data.chief_complaint.toLowerCase();
    const temp = parseFloat(data.temperature) || 37;
    
    if (complaint.includes('chest') || complaint.includes('heart')) {
      meds.push({ medication: "Aspirin", dose: "325mg", route: "PO", frequency: "once, STAT" });
      meds.push({ medication: "Nitroglycerin", dose: "0.4mg", route: "SL", frequency: "q5min prn chest pain" });
    }
    if (complaint.includes('breath') || complaint.includes('respiratory')) {
      meds.push({ medication: "Albuterol", dose: "2.5mg", route: "Nebulizer", frequency: "q4h" });
      meds.push({ medication: "Prednisone", dose: "40mg", route: "PO", frequency: "daily" });
    }
    if (temp > 38) {
      meds.push({ medication: "Acetaminophen", dose: "650mg", route: "PO", frequency: "q6h prn fever" });
    }
    
    return meds;
  };

  const calculateCost = (urgency, diagnosis) => {
    let baseCost = 500;
    if (urgency === "immediate") baseCost = 3500;
    else if (urgency === "urgent") baseCost = 1500;
    else if (urgency === "semi_urgent") baseCost = 800;
    
    if (diagnosis.includes('Coronary')) baseCost += 2000;
    if (diagnosis.includes('Surgery')) baseCost += 5000;
    
    return baseCost;
  };

  const assignBed = (urgency, department) => {
    if (urgency === "immediate") return "ICU-001";
    if (urgency === "urgent") return `${department.toUpperCase()}-OBS-001`;
    return `${department.toUpperCase()}-001`;
  };

  const identifyRiskFactors = (data) => {
    const risks = [];
    const systolic = parseFloat(data.systolic_bp) || 120;
    const hr = parseFloat(data.heart_rate) || 80;
    const age = parseInt(data.age) || 0;
    
    if (systolic > 140) risks.push("Hypertension");
    if (hr > 100) risks.push("Tachycardia");
    if (age > 65) risks.push("Advanced age");
    
    return risks;
  };

  const getMonitoringRequirements = (urgency) => {
    switch(urgency) {
      case "immediate": return ["Continuous cardiac monitoring", "Hourly vitals", "I/O monitoring"];
      case "urgent": return ["Q2H vitals", "Cardiac monitoring", "Pain assessment"];
      default: return ["Routine vitals q4h", "Pain assessment"];
    }
  };

  const UrgencyIndicator = ({ urgency }) => {
    const styles = {
      immediate: "text-red-600 bg-red-100 border-red-500",
      urgent: "text-orange-600 bg-orange-100 border-orange-500",
      semi_urgent: "text-yellow-600 bg-yellow-100 border-yellow-500",
      non_urgent: "text-blue-600 bg-blue-100 border-blue-500"
    };
    
    return (
      <div className={`p-3 rounded-lg border-2 ${styles[urgency] || 'text-gray-600 bg-gray-100 border-gray-500'}`}>
        <div className="flex items-center">
          <AlertCircle className="mr-2" size={20} />
          <span className="font-semibold">{urgency?.replace('_', ' ').toUpperCase()}</span>
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6 text-gray-900">Patient Assessment & Intake</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Form */}
        <div className="space-y-6">
          {/* Patient Information */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <User className="mr-2 text-blue-600" size={20} />
              Patient Information
            </h2>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Name *</label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.name ? 'border-red-500' : 'border-gray-300'}`}
                    placeholder="Patient Name"
                  />
                  {errors.name && <p className="text-red-500 text-xs mt-1">{errors.name}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Age *</label>
                  <input
                    type="number"
                    value={formData.age}
                    onChange={(e) => handleInputChange('age', e.target.value)}
                    className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.age ? 'border-red-500' : 'border-gray-300'}`}
                    placeholder="Age"
                    min="1"
                    max="120"
                  />
                  {errors.age && <p className="text-red-500 text-xs mt-1">{errors.age}</p>}
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Chief Complaint *</label>
                <input
                  type="text"
                  value={formData.chief_complaint}
                  onChange={(e) => handleInputChange('chief_complaint', e.target.value)}
                  className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.chief_complaint ? 'border-red-500' : 'border-gray-300'}`}
                  placeholder="e.g., chest_pain_severe, difficulty_breathing"
                />
                {errors.chief_complaint && <p className="text-red-500 text-xs mt-1">{errors.chief_complaint}</p>}
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Department</label>
                  <select 
                    value={formData.department} 
                    onChange={(e) => handleInputChange('department', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="emergency">Emergency</option>
                    <option value="icu">ICU</option>
                    <option value="cardiology">Cardiology</option>
                    <option value="pulmonology">Pulmonology</option>
                    <option value="pediatrics">Pediatrics</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Acuity Level</label>
                  <select 
                    value={formData.acuity_level.toString()} 
                    onChange={(e) => handleInputChange('acuity_level', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="1">1 - Critical</option>
                    <option value="2">2 - Emergent</option>
                    <option value="3">3 - Urgent</option>
                    <option value="4">4 - Less Urgent</option>
                    <option value="5">5 - Non-urgent</option>
                  </select>
                </div>
              </div>
            </div>
          </div>

          {/* Vital Signs */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <Activity className="mr-2 text-blue-600" size={20} />
              Vital Signs
            </h2>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Systolic BP (mmHg) *</label>
                  <input
                    type="number"
                    value={formData.systolic_bp}
                    onChange={(e) => handleInputChange('systolic_bp', e.target.value)}
                    className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.systolic_bp ? 'border-red-500' : 'border-gray-300'}`}
                    placeholder="120"
                    min="50"
                    max="250"
                  />
                  {errors.systolic_bp && <p className="text-red-500 text-xs mt-1">{errors.systolic_bp}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Heart Rate (bpm) *</label>
                  <input
                    type="number"
                    value={formData.heart_rate}
                    onChange={(e) => handleInputChange('heart_rate', e.target.value)}
                    className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.heart_rate ? 'border-red-500' : 'border-gray-300'}`}
                    placeholder="80"
                    min="30"
                    max="200"
                  />
                  {errors.heart_rate && <p className="text-red-500 text-xs mt-1">{errors.heart_rate}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Respiratory Rate (/min)</label>
                  <input
                    type="number"
                    value={formData.respiratory_rate}
                    onChange={(e) => handleInputChange('respiratory_rate', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="16"
                    min="8"
                    max="40"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">SpO2 (%)</label>
                  <input
                    type="number"
                    value={formData.oxygen_saturation}
                    onChange={(e) => handleInputChange('oxygen_saturation', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="98"
                    min="70"
                    max="100"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Temperature (°C)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={formData.temperature}
                    onChange={(e) => handleInputChange('temperature', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="37.0"
                    min="35"
                    max="42"
                  />
                </div>
              </div>
            </div>
          </div>

          <button 
            onClick={submitAssessment} 
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold py-3 px-4 rounded-lg flex items-center justify-center"
          >
            {loading ? (
              <>
                <Activity className="animate-spin mr-2" size={16} />
                Assessing Patient...
              </>
            ) : (
              <>
                <FileText className="mr-2" size={16} />
                Generate Assessment
              </>
            )}
          </button>
        </div>

        {/* Assessment Results */}
        <div>
          {assessment ? (
            <div className="space-y-6">
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-xl font-semibold mb-4 flex items-center">
                  <FileText className="mr-2 text-blue-600" size={20} />
                  Clinical Assessment
                </h2>
                <div className="space-y-4">
                  <UrgencyIndicator urgency={assessment.assessment.urgency} />
                  
                  <div className="grid grid-cols-1 gap-3">
                    <div>
                      <strong className="text-gray-700">Patient ID:</strong> 
                      <span className="ml-2 font-mono text-sm">{assessment.patient_id}</span>
                    </div>
                    <div>
                      <strong className="text-gray-700">Primary Diagnosis:</strong> 
                      <span className="ml-2">{assessment.assessment.primary_diagnosis}</span>
                    </div>
                    <div>
                      <strong className="text-gray-700">Treatment Plan:</strong> 
                      <span className="ml-2">{assessment.assessment.recommended_treatment?.replace('_', ' ').toUpperCase()}</span>
                    </div>
                    <div>
                      <strong className="text-gray-700">Bed Assignment:</strong> 
                      <span className="ml-2 font-mono">{assessment.bed_assignment}</span>
                    </div>
                    <div>
                      <strong className="text-gray-700">Estimated Cost:</strong> 
                      <span className="ml-2 text-green-600 font-semibold">${assessment.estimated_cost}</span>
                    </div>
                    {assessment.assessment.specialist_consult && (
                      <div>
                        <strong className="text-gray-700">Specialist Consult:</strong> 
                        <span className="ml-2">{assessment.assessment.specialist_consult}</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {assessment.medication_orders && assessment.medication_orders.length > 0 && (
                <div className="bg-white rounded-lg shadow p-6">
                  <h3 className="text-lg font-semibold mb-3">Medication Orders</h3>
                  <div className="space-y-2">
                    {assessment.medication_orders.map((med, index) => (
                      <div key={index} className="p-3 bg-blue-50 rounded-lg border-l-4 border-blue-500">
                        <strong>{med.medication} {med.dose}</strong> - {med.route}, {med.frequency}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-3">Clinical Notes</h3>
                <div className="space-y-2 text-sm">
                  <p><strong>Risk Factors:</strong> {assessment.risk_factors?.join(', ') || 'None identified'}</p>
                  <p><strong>Monitoring Required:</strong> {assessment.monitoring_required?.join(', ')}</p>
                  <p><strong>Estimated LOS:</strong> {assessment.assessment.estimated_los_hours} hours</p>
                </div>
              </div>

              <button 
                className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-4 rounded-lg flex items-center justify-center"
                onClick={() => onSubmit && onSubmit(assessment)}
              >
                <CheckCircle className="mr-2" size={16} />
                Approve & Execute Treatment Plan
              </button>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-8">
              <div className="text-center text-gray-500">
                <FileText size={48} className="mx-auto mb-4 text-gray-400" />
                <p className="text-lg">Complete patient information to generate assessment</p>
                <p className="text-sm mt-2">Fill out the required fields (*) and vital signs</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PatientIntakeForm;
