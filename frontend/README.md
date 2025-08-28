# 🏥 Patient Surge Management System - React UI

A comprehensive React.js frontend for the AI-powered Patient Surge Management System, designed for healthcare professionals to manage patient flow, surge predictions, and resource allocation.

## 🚀 Features

### 📊 **Patient Dashboard**
- **Real-time Patient Queue**: View all current emergency patients with urgency indicators
- **Detailed Patient View**: Complete vital signs, assessment, and treatment plans
- **Treatment Approval**: Review and approve AI-generated treatment recommendations
- **Cost Estimation**: Real-time treatment cost calculations

### 🆕 **Patient Intake**
- **Comprehensive Intake Form**: Patient demographics, symptoms, vital signs
- **Real-time Assessment**: AI-powered clinical decision support
- **Urgency Classification**: Automatic triage based on symptoms and vitals
- **Treatment Recommendations**: Evidence-based medication and care plans

### 📈 **Surge Analytics**
- **Surge Prediction Dashboard**: Visual forecasting of patient volume spikes
- **Department Load Distribution**: Real-time capacity monitoring
- **Resource Utilization**: Bed, staff, and equipment tracking
- **AI Recommendations**: Automated staffing and supply chain suggestions

## 🛠️ Technology Stack

- **React 18** with functional components and hooks
- **React Router** for navigation
- **Tailwind CSS** for styling
- **Recharts** for data visualization
- **Lucide React** for icons
- **Axios** for API communication

## 📁 Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/          # Reusable UI components
│   ├── pages/              # Main application pages
│   │   ├── PatientDashboard.js    # Emergency queue & patient details
│   │   ├── PatientIntakeForm.js   # New patient assessment
│   │   └── SurgeDashboard.js      # Analytics & predictions
│   ├── services/
│   │   └── api.js          # API service layer
│   ├── App.js              # Main application component
│   ├── index.js            # React entry point
│   └── index.css           # Global styles
├── package.json
└── tailwind.config.js
```

## 🚀 Getting Started

### Prerequisites
- Node.js 16+ 
- npm or yarn
- Backend API running on http://localhost:8000 (optional - uses mock data as fallback)

### Installation

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

4. **Open application:**
   - URL: http://localhost:3000
   - The app will automatically reload on file changes

### Build for Production

```bash
npm run build
```

This creates an optimized production build in the `build/` folder.

## 🎯 Core Workflows

### 1. **Patient Assessment Workflow**
1. Navigate to "New Patient" tab
2. Fill patient information and vital signs
3. Click "Generate Assessment" 
4. Review AI-generated diagnosis and treatment plan
5. Approve treatment to add to queue

### 2. **Emergency Queue Management**
1. View patients sorted by urgency on main dashboard
2. Click patient to see detailed assessment
3. Review vital signs, medications, and clinical notes
4. Approve treatment plans or request specialist consults

### 3. **Surge Monitoring**
1. Access "Surge Analytics" for predictions
2. Monitor department load distribution
3. Review AI recommendations for staffing/supplies
4. Track resource utilization metrics

## 🔧 API Integration

The UI integrates with the Python backend via REST APIs:

```javascript
// Example API calls
const assessment = await assessPatient({
  patient_data: patientInfo,
  vital_signs: vitals,
  chief_complaint: symptoms
});

const surgeStatus = await getSurgeStatus();
const patientQueue = await getPatientQueue();
```

### API Endpoints Used:
- `POST /api/patients/assess` - Generate patient assessment
- `GET /api/patients/queue` - Get current patient queue
- `GET /api/surge/status` - Get surge predictions
- `GET /api/surge/analytics` - Get detailed analytics
- `POST /api/treatment/approve` - Approve treatment plans

## 🎨 UI Components

### **Patient Card**
```jsx
<PatientCard 
  patient={patientData}
  urgency="immediate"
  onSelect={handlePatientSelect}
/>
```

### **Vital Signs Display**
```jsx
<VitalSignsCard 
  vitals={{
    systolic_bp: 180,
    heart_rate: 110,
    temperature: 37.2
  }}
/>
```

### **Urgency Badge**
```jsx
<UrgencyBadge urgency="immediate" />
// Renders color-coded urgency indicator
```

## 📊 Data Visualization

### **Charts Used:**
- **Line Charts**: Patient volume trends over time
- **Bar Charts**: Department load distribution
- **Progress Bars**: Resource utilization
- **Metric Cards**: Key performance indicators

### **Responsive Design:**
- Mobile-first approach with Tailwind CSS
- Grid layouts that adapt to screen size
- Touch-friendly interface for tablets

## 🔒 Security Features

- **API Authentication**: Bearer token support
- **Input Validation**: Form validation with error handling
- **Error Boundaries**: Graceful error handling
- **Mock Data Fallback**: Continues working if API is unavailable

## 🧪 Development Features

### **Mock Data**
- Built-in mock data for development
- Realistic patient scenarios
- Surge prediction simulations

### **Error Handling**
- API failure graceful degradation
- Form validation with user feedback
- Loading states and error messages

## 🚀 Deployment

### **Environment Variables**
Create `.env` file:
```
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_ENVIRONMENT=development
```

### **Production Build**
```bash
npm run build
# Serve build/ folder with any static file server
```

## 🔄 Integration with Backend

The React UI is designed to work seamlessly with the Python backend system:

1. **Real-time Updates**: Polling for latest patient data
2. **Assessment Integration**: Direct integration with clinical decision engine  
3. **Surge Predictions**: Live data from AI agents
4. **Cost Calculations**: Dynamic pricing based on treatment plans

## 🎯 Usage Examples

### **Adding a New Patient:**
1. Fill out intake form with patient details
2. Enter vital signs (BP, HR, temperature, etc.)
3. Describe chief complaint
4. AI generates assessment with urgency level
5. Review treatment recommendations
6. Approve to add to emergency queue

### **Managing Emergency Queue:**
1. View patients sorted by urgency
2. Red badges = immediate attention
3. Click patient for detailed view
4. Review medication orders and bed assignments
5. Approve treatments or request consultations

### **Monitoring Surge Predictions:**
1. Check surge alert banners
2. Review predicted volume increases
3. Monitor department-specific impacts
4. Implement AI recommendations for resources

## 🔧 Customization

### **Adding New Components:**
```jsx
import { ComponentName } from './components/ComponentName';

// Use in your pages
<ComponentName prop={value} />
```

### **Modifying API Endpoints:**
Edit `src/services/api.js` to change API URLs or add new endpoints.

### **Styling Changes:**
Modify `tailwind.config.js` for theme customization or add custom CSS in `index.css`.

---

## 🏆 **Ready to Use!**

The React UI is now fully functional and ready for healthcare professionals to:
- ✅ Assess patients with AI recommendations
- ✅ Manage emergency department queues  
- ✅ Monitor surge predictions and resource utilization
- ✅ Make data-driven clinical decisions

**Start the development server and begin managing patient surge!** 🚀
