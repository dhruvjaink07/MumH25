import React, { useState, useEffect } from 'react';
import { TrendingUp, AlertTriangle, Users, Activity, Clock, BarChart3 } from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { getSurgeStatus, getSurgeAnalytics } from '../services/api';

const SurgeDashboard = () => {
  const [surgeData, setSurgeData] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('24h');

  useEffect(() => {
    loadSurgeData();
  }, [timeRange]);

  const loadSurgeData = async () => {
    try {
      setLoading(true);
      const [surgeStatus, surgeAnalytics] = await Promise.all([
        getSurgeStatus(),
        getSurgeAnalytics(timeRange)
      ]);
      
      setSurgeData(surgeStatus);
      setAnalytics(surgeAnalytics);
    } catch (error) {
      console.error('Failed to load surge data:', error);
      // Use mock data
      setSurgeData(mockSurgeData);
      setAnalytics(mockAnalytics);
    } finally {
      setLoading(false);
    }
  };

  // Mock data for development
  const mockSurgeData = {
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

  const mockAnalytics = {
    patient_volume_trend: [
      { time: '00:00', volume: 12, prediction: 15 },
      { time: '04:00', volume: 8, prediction: 10 },
      { time: '08:00', volume: 25, prediction: 32 },
      { time: '12:00', volume: 35, prediction: 45 },
      { time: '16:00', volume: 42, prediction: 58 },
      { time: '20:00', volume: 38, prediction: 52 },
    ],
    department_distribution: [
      { department: 'Emergency', current: 45, predicted: 62, color: '#ef4444' },
      { department: 'ICU', current: 12, predicted: 15, color: '#f97316' },
      { department: 'Cardiology', current: 18, predicted: 22, color: '#eab308' },
      { department: 'Pulmonology', current: 25, predicted: 38, color: '#22c55e' },
      { department: 'Pediatrics', current: 15, predicted: 18, color: '#3b82f6' },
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

  const COLORS = ['#ef4444', '#f97316', '#eab308', '#22c55e', '#3b82f6', '#8b5cf6'];

  const AlertLevelIndicator = ({ level }) => {
    const styles = {
      normal: "bg-green-100 text-green-800 border-green-500",
      watch: "bg-yellow-100 text-yellow-800 border-yellow-500",
      alert: "bg-red-100 text-red-800 border-red-500"
    };

    return (
      <div className={`p-4 rounded-lg border-2 ${styles[level] || styles.normal}`}>
        <div className="flex items-center">
          <AlertTriangle className="mr-3" size={24} />
          <div>
            <h3 className="font-bold text-lg">Surge Level: {level?.toUpperCase()}</h3>
            <p className="text-sm opacity-80">Current system status</p>
          </div>
        </div>
      </div>
    );
  };

  const MetricCard = ({ title, value, subtitle, icon: Icon, color = "blue" }) => (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center">
        <div className={`p-3 rounded-lg bg-${color}-100`}>
          <Icon className={`h-6 w-6 text-${color}-600`} />
        </div>
        <div className="ml-4">
          <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          {subtitle && <p className="text-sm text-gray-600">{subtitle}</p>}
        </div>
      </div>
    </div>
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <Activity className="animate-spin h-8 w-8 text-blue-600 mx-auto mb-4" />
          <p className="text-gray-600">Loading surge analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Surge Management Dashboard</h1>
        <div className="flex space-x-2">
          <select 
            value={timeRange} 
            onChange={(e) => setTimeRange(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="24h">Last 24 Hours</option>
            <option value="7d">Last 7 Days</option>
            <option value="30d">Last 30 Days</option>
          </select>
        </div>
      </div>

      {/* Alert Status */}
      <div className="mb-6">
        <AlertLevelIndicator level={surgeData?.current_level} />
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <MetricCard 
          title="Predicted Increase"
          value={`${surgeData?.predicted_surge?.expected_increase_percent || 0}%`}
          subtitle={surgeData?.predicted_surge?.time_window}
          icon={TrendingUp}
          color="red"
        />
        <MetricCard 
          title="Current Volume"
          value={analytics?.department_distribution?.reduce((sum, dept) => sum + dept.current, 0) || 0}
          subtitle="Active patients"
          icon={Users}
          color="blue"
        />
        <MetricCard 
          title="Bed Utilization"
          value={`${analytics?.resource_utilization?.beds?.utilization?.toFixed(1) || 0}%`}
          subtitle={`${analytics?.resource_utilization?.beds?.current}/${analytics?.resource_utilization?.beds?.capacity} beds`}
          icon={Activity}
          color="green"
        />
        <MetricCard 
          title="Confidence"
          value={`${((surgeData?.predicted_surge?.confidence || 0) * 100).toFixed(0)}%`}
          subtitle="Prediction accuracy"
          icon={BarChart3}
          color="purple"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        {/* Patient Volume Trend */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Patient Volume Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={analytics?.patient_volume_trend || []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="volume" stroke="#3b82f6" name="Current" strokeWidth={2} />
              <Line type="monotone" dataKey="prediction" stroke="#ef4444" name="Predicted" strokeWidth={2} strokeDasharray="5 5" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Department Distribution */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Department Load Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={analytics?.department_distribution || []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="department" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="current" fill="#3b82f6" name="Current" />
              <Bar dataKey="predicted" fill="#ef4444" name="Predicted" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Surge Factors */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Contributing Factors</h3>
          <div className="space-y-4">
            {analytics?.surge_factors?.map((factor, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <span className="font-medium">{factor.factor}</span>
                  <span className={`ml-2 text-sm ${factor.trend === 'increasing' ? 'text-red-600' : factor.trend === 'decreasing' ? 'text-green-600' : 'text-gray-600'}`}>
                    ({factor.trend})
                  </span>
                </div>
                <div className="text-right">
                  <span className="text-lg font-bold">{factor.impact}%</span>
                  <div className="text-xs text-gray-500">impact</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Resource Utilization</h3>
          <div className="space-y-4">
            <div className="p-4 bg-gray-50 rounded-lg">
              <div className="flex justify-between items-center mb-2">
                <span className="font-medium">Hospital Beds</span>
                <span className="text-lg font-bold">{analytics?.resource_utilization?.beds?.utilization?.toFixed(1)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full" 
                  style={{width: `${analytics?.resource_utilization?.beds?.utilization}%`}}
                ></div>
              </div>
              <div className="text-xs text-gray-600 mt-1">
                {analytics?.resource_utilization?.beds?.current}/{analytics?.resource_utilization?.beds?.capacity} beds occupied
              </div>
            </div>

            <div className="p-4 bg-gray-50 rounded-lg">
              <div className="flex justify-between items-center mb-2">
                <span className="font-medium">Staffing Level</span>
                <span className="text-lg font-bold text-red-600">-{analytics?.resource_utilization?.staff?.shortage}</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-red-600 h-2 rounded-full" 
                  style={{width: `${(analytics?.resource_utilization?.staff?.current / analytics?.resource_utilization?.staff?.required) * 100}%`}}
                ></div>
              </div>
              <div className="text-xs text-gray-600 mt-1">
                {analytics?.resource_utilization?.staff?.current}/{analytics?.resource_utilization?.staff?.required} staff required
              </div>
            </div>

            <div className="p-4 bg-gray-50 rounded-lg">
              <div className="flex justify-between items-center mb-2">
                <span className="font-medium">Ventilators</span>
                <span className="text-lg font-bold">{analytics?.resource_utilization?.equipment?.utilization?.toFixed(1)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-green-600 h-2 rounded-full" 
                  style={{width: `${analytics?.resource_utilization?.equipment?.utilization}%`}}
                ></div>
              </div>
              <div className="text-xs text-gray-600 mt-1">
                {analytics?.resource_utilization?.equipment?.ventilators}/{analytics?.resource_utilization?.equipment?.available} in use
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Recommendations */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold mb-4">AI Recommendations</h3>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div>
            <h4 className="font-medium text-gray-900 mb-3 flex items-center">
              <Users className="mr-2 text-blue-600" size={16} />
              Staffing
            </h4>
            <ul className="space-y-2">
              {surgeData?.recommendations?.staffing?.map((rec, index) => (
                <li key={index} className="text-sm p-2 bg-blue-50 rounded border-l-4 border-blue-500">
                  {rec}
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="font-medium text-gray-900 mb-3 flex items-center">
              <Activity className="mr-2 text-green-600" size={16} />
              Supplies
            </h4>
            <ul className="space-y-2">
              {surgeData?.recommendations?.supplies?.map((rec, index) => (
                <li key={index} className="text-sm p-2 bg-green-50 rounded border-l-4 border-green-500">
                  {rec}
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="font-medium text-gray-900 mb-3 flex items-center">
              <AlertTriangle className="mr-2 text-orange-600" size={16} />
              Patient Communication
            </h4>
            <ul className="space-y-2">
              {surgeData?.recommendations?.patient_advisories?.map((rec, index) => (
                <li key={index} className="text-sm p-2 bg-orange-50 rounded border-l-4 border-orange-500">
                  {rec}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SurgeDashboard;
