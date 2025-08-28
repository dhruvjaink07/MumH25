import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth tokens if needed
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling errors
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Patient API functions
export const assessPatient = async (patientData) => {
  try {
    const response = await api.post('/patients/assess', patientData);
    return response;
  } catch (error) {
    console.error('Failed to assess patient:', error);
    throw error;
  }
};

export const getPatientQueue = async () => {
  try {
    const response = await api.get('/patients/queue');
    return response;
  } catch (error) {
    console.error('Failed to get patient queue:', error);
    // Return mock data if API fails
    return {
      patients: [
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
        }
      ],
      total_count: 2
    };
  }
};

export const getPatientReport = async (patientId) => {
  try {
    const response = await api.get(`/reports/patient/${patientId}`);
    return response;
  } catch (error) {
    console.error('Failed to get patient report:', error);
    throw error;
  }
};

export const approveTreatment = async (patientId, treatmentPlan) => {
  try {
    const response = await api.post('/treatment/approve', {
      patient_id: patientId,
      treatment_plan: treatmentPlan
    });
    return response;
  } catch (error) {
    console.error('Failed to approve treatment:', error);
    throw error;
  }
};

// Surge management API functions
export const getSurgeStatus = async () => {
  try {
    const response = await api.get('/surge/status');
    return response;
  } catch (error) {
    console.error('Failed to get surge status:', error);
    // Return mock data if API fails
    return {
      current_level: "alert",
      predicted_surge: {
        department: "emergency",
        expected_increase_percent: 38,
        time_window: "next 72 hours",
        primary_driver: "festival + AQI spike",
        confidence: 0.87
      },
      recommendations: {
        staffing: [
          "Add 1 extra triage nurse per evening shift",
          "Add 1 respiratory therapist per evening shift",
          "Authorize overtime for 1 physician"
        ],
        supplies: [
          "Increase nebulizer kit stock by 25%",
          "Order additional N95 masks",
          "Prepare 4 extra oxygen concentrators"
        ],
        patient_advisories: [
          "Alert COPD/asthma patients about air quality",
          "Promote telehealth for non-urgent respiratory symptoms"
        ]
      }
    };
  }
};

export const getSurgeAnalytics = async (timeRange = '24h') => {
  try {
    const response = await api.get(`/surge/analytics?range=${timeRange}`);
    return response;
  } catch (error) {
    console.error('Failed to get surge analytics:', error);
    // Return mock data if API fails
    return {
      patient_volume_trend: [
        { time: '00:00', volume: 12, prediction: 15 },
        { time: '04:00', volume: 8, prediction: 10 },
        { time: '08:00', volume: 25, prediction: 32 },
        { time: '12:00', volume: 35, prediction: 45 },
        { time: '16:00', volume: 42, prediction: 58 },
        { time: '20:00', volume: 38, prediction: 52 },
      ],
      department_distribution: [
        { department: 'Emergency', current: 45, predicted: 62 },
        { department: 'ICU', current: 12, predicted: 15 },
        { department: 'Cardiology', current: 18, predicted: 22 },
        { department: 'Pulmonology', current: 25, predicted: 38 },
        { department: 'Pediatrics', current: 15, predicted: 18 },
      ],
      surge_factors: [
        { factor: 'Weather/AQI', impact: 35, trend: 'increasing' },
        { factor: 'Seasonal Pattern', impact: 25, trend: 'stable' },
        { factor: 'Festival Events', impact: 40, trend: 'increasing' },
      ],
      resource_utilization: {
        beds: { current: 85, capacity: 120, utilization: 70.8 },
        staff: { current: 45, required: 52, shortage: 7 },
        equipment: { ventilators: 8, available: 12, utilization: 66.7 }
      }
    };
  }
};

// Department and resource management
export const getDepartmentStatus = async () => {
  try {
    const response = await api.get('/departments/status');
    return response;
  } catch (error) {
    console.error('Failed to get department status:', error);
    throw error;
  }
};

export const updateResourceAllocation = async (resourceData) => {
  try {
    const response = await api.post('/resources/allocate', resourceData);
    return response;
  } catch (error) {
    console.error('Failed to update resource allocation:', error);
    throw error;
  }
};

// Notification and alert management
export const getNotifications = async () => {
  try {
    const response = await api.get('/notifications');
    return response;
  } catch (error) {
    console.error('Failed to get notifications:', error);
    return { notifications: [] };
  }
};

export const markNotificationRead = async (notificationId) => {
  try {
    const response = await api.patch(`/notifications/${notificationId}/read`);
    return response;
  } catch (error) {
    console.error('Failed to mark notification as read:', error);
    throw error;
  }
};

// Export all functions as default object
const apiService = {
  assessPatient,
  getPatientQueue,
  getPatientReport,
  approveTreatment,
  getSurgeStatus,
  getSurgeAnalytics,
  getDepartmentStatus,
  updateResourceAllocation,
  getNotifications,
  markNotificationRead,
};

export default apiService;
