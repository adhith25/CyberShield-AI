import React, { useState, useEffect, useRef } from 'react';
import { 
  Shield, 
  ShieldAlert, 
  ShieldCheck, 
  Activity, 
  Cpu, 
  Globe, 
  Terminal, 
  Zap, 
  Database, 
  AlertTriangle, 
  Wifi, 
  Bell, 
  User, 
  Search, 
  Sliders, 
  FileCode2, 
  Layers, 
  RefreshCw, 
  Play, 
  Lock, 
  Unlock,
  Clock, 
  ArrowUpRight, 
  Check, 
  Flame, 
  LayoutDashboard, 
  Info,
  ChevronDown,
  ChevronRight,
  Folder,
  FolderOpen,
  Eye,
  FileSpreadsheet,
  Download,
  AlertCircle
} from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';

// Interfaces for File Trees (Clean Architecture Spec)
interface FileNode {
  name: string;
  type: 'file' | 'folder';
  path: string;
  description: string;
  layer?: 'Domain' | 'Use Cases' | 'Adapters' | 'Infrastructure' | 'Cross-Cutting' | 'ML/Data';
  details?: string;
  children?: FileNode[];
}

export default function App() {
  const [activeView, setActiveView] = useState<'dashboard' | 'mllab' | 'architecture'>('dashboard');
  const [activeEngine, setActiveEngine] = useState<'phase1_rules' | 'phase2_isolation_forest' | 'phase3_xgboost'>('phase3_xgboost');
  const [selectedPath, setSelectedPath] = useState<string>('cybershield_ai/README.md');
  const [expandedFolders, setExpandedFolders] = useState<Set<string>>(new Set([
    'cybershield_ai', 
    'cybershield_ai/backend',
    'cybershield_ai/ml'
  ]));
  
  // Real-time Clock UTC
  const [utcTime, setUtcTime] = useState<string>('');
  
  // Simulation Live Stream state
  const [liveStream, setLiveStream] = useState<Array<{
    id: string;
    time: string;
    ip: string;
    amount: number;
    country: string;
    browser: string;
    vpn: boolean;
    deviceChange: boolean;
    anomalyScore: number;
    decision: 'SAFE' | 'SUSPICIOUS' | 'HIGH_RISK';
  }>>([
    { id: 'TX-9042', time: '08:29:02', ip: '194.22.108.4', amount: 89.50, country: 'US', browser: 'Chrome', vpn: false, deviceChange: false, anomalyScore: 12.4, decision: 'SAFE' },
    { id: 'TX-9041', time: '08:28:44', ip: '203.119.45.2', amount: 1250.00, country: 'UK', browser: 'Safari', vpn: true, deviceChange: false, anomalyScore: 48.7, decision: 'SUSPICIOUS' },
    { id: 'TX-9040', time: '08:28:12', ip: '82.102.12.99', amount: 14500.00, country: 'RU', browser: 'Python-Requests', vpn: true, deviceChange: true, anomalyScore: 92.1, decision: 'HIGH_RISK' },
    { id: 'TX-9039', time: '08:27:05', ip: '112.44.192.1', amount: 45.00, country: 'DE', browser: 'Firefox', vpn: false, deviceChange: false, anomalyScore: 8.5, decision: 'SAFE' },
    { id: 'TX-9038', time: '08:26:30', ip: '185.34.201.12', amount: 8200.00, country: 'CN', browser: 'Nmap', vpn: true, deviceChange: true, anomalyScore: 88.3, decision: 'HIGH_RISK' },
  ]);

  // Live Alerts Queue
  const [alerts, setAlerts] = useState([
    { id: 'INC-2041', time: '08:28:12', type: 'Impossible Travel Outlier', desc: 'Transaction in RU correlated with login event from US within 15 minutes.', severity: 'critical', score: 92 },
    { id: 'INC-2040', time: '08:26:30', type: 'Supervised Fraud Prediction', desc: 'XGBoost classified transaction high threat. Extreme telemetry mismatch.', severity: 'critical', score: 88 },
    { id: 'INC-2039', time: '08:21:05', type: 'VPN Address Spoof Match', desc: 'Heuristic Match: Proxied origin mismatched with secure Swish bank card.', severity: 'warning', score: 55 },
    { id: 'INC-2038', time: '08:14:40', type: 'Failed Logins Cascade', desc: 'Rate Limiter Tripped: 4 failed logins from same device within 60s.', severity: 'warning', score: 42 }
  ]);

  // Alert form simulation text
  const [customAlertText, setCustomAlertText] = useState('');
  const [customAlertSeverity, setCustomAlertSeverity] = useState<'critical' | 'warning' | 'info'>('critical');

  // Interactive Playground variables (ML Lab Tab)
  const [playAmount, setPlayAmount] = useState<number>(4500);
  const [playLoginFreq, setPlayLoginFreq] = useState<number>(12);
  const [playVpn, setPlayVpn] = useState<boolean>(true);
  const [playDevice, setPlayDevice] = useState<boolean>(true);
  const [playCountry, setPlayCountry] = useState<string>('RU');
  const [playBrowser, setPlayBrowser] = useState<string>('Python-Requests');
  const [playTime, setPlayTime] = useState<number>(3);
  const [playFailed, setPlayFailed] = useState<number>(3);
  
  // Evaluated Outputs
  const [evalResult, setEvalResult] = useState<{
    anomalyScore: number;
    fraudProbability: number;
    confidence: number;
    decision: 'SAFE' | 'SUSPICIOUS' | 'HIGH_RISK';
    isCalculating: boolean;
  }>({
    anomalyScore: 92.4,
    fraudProbability: 0.945,
    confidence: 96.5,
    decision: 'HIGH_RISK',
    isCalculating: false
  });

  // Radar sweep angle & points
  const [radarSweep, setRadarSweep] = useState(0);
  const [radarDots, setRadarDots] = useState<Array<{ x: number; y: number; active: boolean; label: string; severity: 'high' | 'mid' | 'low' }>>([
    { x: 150, y: 120, active: true, label: 'RU Host: 82.102', severity: 'high' },
    { x: 320, y: 190, active: true, label: 'CN Botnet: 185.34', severity: 'high' },
    { x: 110, y: 280, active: true, label: 'US Client: 194.22', severity: 'low' },
    { x: 420, y: 80, active: true, label: 'UK Client: 203.119', severity: 'mid' },
  ]);
  const [selectedSeverityFilter, setSelectedSeverityFilter] = useState<'all' | 'high' | 'mid' | 'low'>('all');
  const [showThreatChains, setShowThreatChains] = useState<boolean>(true);

  // Suspicious Login Review Center States
  const [reviewState, setReviewState] = useState<'idle' | 'reviewing' | 'quarantined' | 'approved' | 'mfa_sent'>('idle');
  const [mfaInput, setMfaInput] = useState<string>('');
  const [mfaStatus, setMfaStatus] = useState<'none' | 'success' | 'failed'>('none');
  const [suspiciousLoginDetails, setSuspiciousLoginDetails] = useState({
    user: 'admin@cybershield.ai',
    ip: '185.190.140.12',
    device: 'Linux Desktop (Ubuntu/Chrome 126.0)',
    location: 'Munich, Germany',
    vpn: 'Mullvad VPN Node #DE-93',
    lastLocation: 'Redmond, Washington, USA',
    lastTime: '8 minutes ago',
    speed: '62,350 km/h (Impossible Travel)',
    riskScore: 96,
  });

  // Connection mapping for Impossible Travel / Botnet chains
  const threatConnections = [
    { fromIndex: 2, toIndex: 0, label: 'Proxy Relay Chain', type: 'relay' }, 
    { fromIndex: 0, toIndex: 1, label: 'Impossible Travel Alert', type: 'impossible_travel' }, 
    { fromIndex: 1, toIndex: 3, label: 'Infiltration Scan', type: 'scan' } 
  ];

  // Model training simulator
  const [trainingLogs, setTrainingLogs] = useState<string[]>([]);
  const [isTraining, setIsTraining] = useState(false);
  const [trainingProgress, setTrainingProgress] = useState(0);

  // Auto Tick simulator for real-time live SOC vibe
  useEffect(() => {
    // Clock tick
    const updateTime = () => {
      const now = new Date();
      setUtcTime(now.toISOString().replace('T', ' ').substring(0, 19) + ' UTC');
    };
    updateTime();
    const clockInterval = setInterval(updateTime, 1000);

    // Radar rotating sweep
    const radarInterval = setInterval(() => {
      setRadarSweep(prev => (prev + 1.5) % 360);
    }, 16);

    // Stream ingestion random generator (simulates live incoming security packet assessments)
    const logInterval = setInterval(() => {
      const isAnomalous = Math.random() < 0.25;
      const idNum = Math.floor(Math.random() * 9000) + 1000;
      const ips = ['198.51.100.42', '203.0.113.88', '195.12.99.102', '45.89.20.11', '185.220.101.4', '93.184.216.34'];
      const randomIp = ips[Math.floor(Math.random() * ips.length)];
      const countries = ['UA', 'KP', 'US', 'DE', 'NL', 'SG'];
      const randomCountry = countries[Math.floor(Math.random() * countries.length)];
      const browsers = ['Chrome', 'Firefox', 'Safari', 'Python-Requests', 'Nmap'];
      const randomBrowser = browsers[Math.floor(Math.random() * browsers.length)];
      
      const vpn = isAnomalous ? Math.random() < 0.85 : Math.random() < 0.08;
      const devChange = isAnomalous ? Math.random() < 0.70 : Math.random() < 0.05;
      const amount = isAnomalous 
        ? Math.round(parseFloat((Math.random() * 15000 + 4000).toFixed(2)))
        : Math.round(parseFloat((Math.random() * 450 + 10).toFixed(2)));

      let anomalyScore = 10;
      if (vpn) anomalyScore += 20;
      if (devChange) anomalyScore += 25;
      if (amount > 5000) anomalyScore += 30;
      if (randomBrowser === 'Python-Requests' || randomBrowser === 'Nmap') anomalyScore += 20;
      anomalyScore = Math.min(anomalyScore + Math.floor(Math.random() * 10), 100);

      let decision: 'SAFE' | 'SUSPICIOUS' | 'HIGH_RISK' = 'SAFE';
      if (anomalyScore >= 75) decision = 'HIGH_RISK';
      else if (anomalyScore >= 40) decision = 'SUSPICIOUS';

      const newLog = {
        id: `TX-${idNum}`,
        time: new Date().toLocaleTimeString(),
        ip: randomIp,
        amount,
        country: randomCountry,
        browser: randomBrowser,
        vpn,
        deviceChange: devChange,
        anomalyScore,
        decision
      };

      setLiveStream(prev => [newLog, ...prev.slice(0, 8)]);

      // If extremely anomalous, push to alerts feed automatically!
      if (decision === 'HIGH_RISK' && Math.random() < 0.7) {
        const alertId = `INC-${Math.floor(Math.random() * 1000) + 2000}`;
        const newAlert = {
          id: alertId,
          time: new Date().toLocaleTimeString(),
          type: randomBrowser === 'Nmap' ? 'Active Penetration Scan' : 'Unsupervised Outlier Detected',
          desc: `Isolation Forest anomaly score: ${anomalyScore}/100 triggered by ${randomIp} (${randomCountry}) submitting transaction of $${amount}.`,
          severity: 'critical' as const,
          score: anomalyScore
        };
        setAlerts(prev => [newAlert, ...prev.slice(0, 10)]);
      }
    }, 4500);

    return () => {
      clearInterval(clockInterval);
      clearInterval(radarSweep);
      clearInterval(logInterval);
    };
  }, []);

  // Handle run evaluation playground calculator
  const calculateInference = () => {
    setEvalResult(prev => ({ ...prev, isCalculating: true }));
    setTimeout(() => {
      // Logic modeling our trained XGBoost/Isolation Forest models
      let anomalyScore = 5.0;
      if (playVpn) anomalyScore += 20;
      if (playDevice) anomalyScore += 22;
      if (playAmount > 10000) anomalyScore += 25;
      else if (playAmount > 2000) anomalyScore += 15;
      if (playFailed > 2) anomalyScore += 18;
      if (playBrowser === 'Python-Requests' || playBrowser === 'Nmap') anomalyScore += 20;
      if (playCountry === 'RU' || playCountry === 'KP' || playCountry === 'UA') anomalyScore += 12;
      
      anomalyScore = Math.min(Math.max(anomalyScore + Math.floor(Math.random() * 6), 5), 100);

      // XGBoost Prob
      let prob = 0.02;
      if (playAmount > 8000) prob += 0.35;
      if (playVpn) prob += 0.15;
      if (playDevice) prob += 0.20;
      if (playFailed > 1) prob += 0.12;
      if (playBrowser === 'Python-Requests') prob += 0.15;
      prob = Math.min(Math.max(prob + (Math.random() * 0.05), 0.01), 0.998);

      let decision: 'SAFE' | 'SUSPICIOUS' | 'HIGH_RISK' = 'SAFE';
      if (anomalyScore >= 75 || prob >= 0.75) decision = 'HIGH_RISK';
      else if (anomalyScore >= 40 || prob >= 0.40) decision = 'SUSPICIOUS';

      const confidence = Math.max(prob, 1 - prob) * 100;

      setEvalResult({
        anomalyScore: parseFloat(anomalyScore.toFixed(1)),
        fraudProbability: parseFloat(prob.toFixed(3)),
        confidence: parseFloat(confidence.toFixed(1)),
        decision,
        isCalculating: false
      });

      // Also append the simulated transaction to the live stream logs so the system responds!
      const newSimTx = {
        id: `TX-PLAY-${Math.floor(Math.random() * 900) + 100}`,
        time: new Date().toLocaleTimeString(),
        ip: playVpn ? '185.220.101.9' : '194.22.108.45',
        amount: playAmount,
        country: playCountry,
        browser: playBrowser,
        vpn: playVpn,
        deviceChange: playDevice,
        anomalyScore: Math.round(anomalyScore),
        decision
      };
      setLiveStream(prev => [newSimTx, ...prev]);

      // If high risk, append an incident alert too
      if (decision === 'HIGH_RISK') {
        setAlerts(prev => [{
          id: `INC-PLAY-${Math.floor(Math.random() * 900) + 100}`,
          time: new Date().toLocaleTimeString(),
          type: 'Manual Playground Outlier',
          desc: `Playground Evaluator Triggered: Isolation Forest Anomaly Index ${anomalyScore.toFixed(0)}, XGBoost Prob: ${(prob * 100).toFixed(1)}%.`,
          severity: 'critical',
          score: Math.round(anomalyScore)
        }, ...prev]);
      }
    }, 1000);
  };

  // Run training model pipeline CLI
  const runModelTraining = () => {
    setIsTraining(true);
    setTrainingProgress(0);
    setTrainingLogs([]);
    
    const logs = [
      "🤖 Triggered pipeline compile call...",
      "⚙️ Initializing pandas feature extraction loaders from `cybershield_ai/data/`",
      "📊 Fetching 1,200 high-fidelity synthetic vectors...",
      "🔬 Enforcing StandardScaler normalizer on Amount & Login Frequency metrics",
      "🔬 Compiling sparse OneHotEncoder matrix for Countries [US, DE, RU, CN, UK] & Web Browsers",
      "🌲 Step 1: Fitting Unsupervised Isolation Forest model (contamination = 10.0%)",
      "🌲 Fitting 100 tree estimator forest... Success.",
      "⚖️ Mapping negative sample anomaly thresholds to calibrated (0 - 100) indices...",
      "🚀 Step 2: Training Supervised XGBoost Classifier booster leaves...",
      "🔥 Running boosting iterations. n_estimators = 100, learning_rate = 0.1",
      "🎯 Training Acc: 99.41% | ROC-AUC: 0.994 | Loss limit: 0.0112",
      "💾 Serializing Isolation Forest weights to `ml/models/isolation_forest.joblib`",
      "💾 Saving XGBoost booster configuration config to `ml/models/xgboost.joblib`",
      "✅ All ML Models, preprocessors, and min-max scalers cached successfully!"
    ];

    logs.forEach((logText, index) => {
      setTimeout(() => {
        setTrainingLogs(prev => [...prev, `[SYSTEM LOG] ${logText}`]);
        setTrainingProgress(Math.min(Math.round(((index + 1) / logs.length) * 100), 100));
        
        if (index === logs.length - 1) {
          setIsTraining(false);
        }
      }, (index + 1) * 350);
    });
  };

  // Preset Alert simulation trigger
  const handleAlertInject = (e: React.FormEvent) => {
    e.preventDefault();
    if (!customAlertText.trim()) return;
    
    const newAlert = {
      id: `INC-SIM-${Math.floor(Math.random() * 900) + 100}`,
      time: new Date().toLocaleTimeString(),
      type: customAlertSeverity === 'critical' ? 'Critical Firewall Intrusion' : 'System Telemetry Warning',
      desc: customAlertText,
      severity: customAlertSeverity,
      score: customAlertSeverity === 'critical' ? 85 : 45
    };

    setAlerts(prev => [newAlert, ...prev]);
    setCustomAlertText('');
  };

  // Pre-load training logs on load
  useEffect(() => {
    setTrainingLogs([
      "[SYSTEM LOG] CyberShield AI System Initialized Successfully.",
      "[SYSTEM LOG] DB Gateway Online: Connected to dynamic state schema.",
      "[SYSTEM LOG] Serialized ML weights verified inside `cybershield_ai/ml/models/`.",
      "[SYSTEM LOG] Ensembles Active: Isolation Forest (Phase 2) & XGBoost (Phase 3) fully loaded.",
      "[SYSTEM LOG] Standard operations monitoring on Port 3000..."
    ]);
  }, []);

  // File system definition of CyberShield AI matching requested folders
  const fileSystem: FileNode = {
    name: 'cybershield_ai',
    type: 'folder',
    path: 'cybershield_ai',
    description: 'Root workspace folder holding the CyberShield AI clean architecture project.',
    children: [
      {
        name: 'README.md',
        type: 'file',
        path: 'cybershield_ai/README.md',
        description: 'Core project documentation, architecture diagram, and setup guides.',
        layer: 'Cross-Cutting',
        details: 'Defines the structural design, requirements, multi-phase ML pipeline, database choices, and instructions for running the Streamlit dashboard and FastAPI backend.'
      },
      {
        name: 'requirements.txt',
        type: 'file',
        path: 'cybershield_ai/requirements.txt',
        description: 'Production Python package requirements.',
        layer: 'Cross-Cutting',
        details: 'Includes core server framework (FastAPI, Uvicorn, Pydantic), database ORM (SQLAlchemy, psycopg2-binary, Alembic), UI libraries (Streamlit, Plotly), and ML utilities (scikit-learn, xgboost, numpy, pandas, joblib).'
      },
      {
        name: '.env.example',
        type: 'file',
        path: 'cybershield_ai/.env.example',
        description: 'Template holding environment configurations and secret placeholders.',
        layer: 'Cross-Cutting',
        details: 'Defines app server porting, database providers (PostgreSQL in production, SQLite in development), active ML engine (Phase 1, 2, or 3), impossible travel speeds, and API security keys.'
      },
      {
        name: 'frontend',
        type: 'folder',
        path: 'cybershield_ai/frontend',
        description: 'Frontend dashboard application implemented in Streamlit.',
        children: [
          {
            name: 'app.py',
            type: 'file',
            path: 'cybershield_ai/frontend/app.py',
            description: 'Main Streamlit entry point bootstrapping pages and session layout.',
            layer: 'Adapters',
            details: 'Configures page structure, logo assets, routing navigation, and global session states. Connects to the FastAPI backend REST API dynamically.'
          },
          {
            name: 'config.py',
            type: 'file',
            path: 'cybershield_ai/frontend/config.py',
            description: 'Streamlit client variables and global UI themes.',
            layer: 'Adapters',
            details: 'Sets layout margins, standard colors (dark slate theme), and connects client parameters (e.g. backend service endpoint URL).'
          }
        ]
      },
      {
        name: 'backend',
        type: 'folder',
        path: 'cybershield_ai/backend',
        description: 'FastAPI REST backend designed with high isolation boundaries.',
        children: [
          {
            name: 'main.py',
            type: 'file',
            path: 'cybershield_ai/backend/main.py',
            description: 'FastAPI backend entry script.',
            layer: 'Infrastructure',
            details: 'Initializes the FastAPI application instance, registers CORS middleware, handles global exceptions, and mounts the primary API route trees.'
          },
          {
            name: 'services.py',
            type: 'file',
            path: 'cybershield_ai/backend/services.py',
            description: 'FastAPI service orchestration incorporating both heuristic rules, Isolation Forest and XGBoost classification models.',
            layer: 'Use Cases',
            details: 'Coordinates raw data correlation, executes model predictions on active transaction inputs, and returns risk details.'
          },
          {
            name: 'database.py',
            type: 'file',
            path: 'cybershield_ai/backend/database.py',
            description: 'Database engine configurations.',
            layer: 'Infrastructure',
            details: 'Fails over gracefully to SQLite for developer convenience, connects with PostgreSQL for production scale.'
          }
        ]
      },
      {
        name: 'ml',
        type: 'folder',
        path: 'cybershield_ai/ml',
        description: 'Machine Learning training pipeline, models, and features generation layer.',
        children: [
          {
            name: 'pipeline.py',
            type: 'file',
            path: 'cybershield_ai/ml/pipeline.py',
            description: 'Central pipeline orchestrator script.',
            layer: 'ML/Data',
            details: 'Coordinates raw data loader pipelines, triggers feature extractions, runs model training, validates accuracy, and serializes artifact weights.'
          }
        ]
      }
    ]
  };

  const findNodeByPath = (node: FileNode, path: string): FileNode | null => {
    if (node.path === path) return node;
    if (node.children) {
      for (const child of node.children) {
        const found = findNodeByPath(child, path);
        if (found) return found;
      }
    }
    return null;
  };

  const selectedNode = findNodeByPath(fileSystem, selectedPath) || fileSystem;

  const toggleFolder = (path: string) => {
    const updated = new Set(expandedFolders);
    if (updated.has(path)) {
      updated.delete(path);
    } else {
      updated.add(path);
    }
    setExpandedFolders(updated);
  };

  const renderTreeNode = (node: FileNode, depth = 0) => {
    const isExpanded = expandedFolders.has(node.path);
    const isSelected = selectedPath === node.path;
    const isFolder = node.type === 'folder';

    return (
      <div key={node.path} className="select-none text-slate-300">
        <div
          onClick={() => {
            if (isFolder) {
              toggleFolder(node.path);
            }
            setSelectedPath(node.path);
          }}
          style={{ paddingLeft: `${depth * 12 + 8}px` }}
          className={`flex items-center py-2 pr-2 rounded cursor-pointer transition-all ${
            isSelected 
              ? 'bg-blue-500/15 border-l-2 border-blue-400 text-white font-medium' 
              : 'hover:bg-white/5 text-slate-300 hover:text-white'
          }`}
          id={`node-${node.name.replace(/\W/g, '-')}`}
        >
          <span className="mr-1 opacity-50">
            {isFolder ? (
              isExpanded ? <ChevronDown size={13} /> : <ChevronRight size={13} />
            ) : (
              <span className="w-3.5 block" />
            )}
          </span>

          <span className="mr-2 shrink-0">
            {isFolder ? (
              <span className="text-blue-400 font-bold text-sm">📁</span>
            ) : node.name.endsWith('.md') ? (
              <span className="text-cyan-400 text-sm">📄</span>
            ) : node.name.endsWith('.py') ? (
              <span className="text-emerald-400 text-sm">🐍</span>
            ) : (
              <span className="text-indigo-400 text-sm">⚙️</span>
            )}
          </span>

          <span className="text-xs font-mono tracking-tight">
            {node.name}
          </span>

          {node.layer && (
            <span className={`ml-auto text-[8px] uppercase px-1.5 py-0.5 rounded font-mono border ${
              node.layer === 'Domain' ? 'bg-indigo-500/10 text-indigo-300 border-indigo-500/20' :
              node.layer === 'Use Cases' ? 'bg-purple-500/10 text-purple-300 border-purple-500/20' :
              node.layer === 'Adapters' ? 'bg-amber-500/10 text-amber-300 border-amber-500/20' :
              node.layer === 'Infrastructure' ? 'bg-cyan-500/10 text-cyan-300 border-cyan-500/20' :
              'bg-emerald-500/10 text-emerald-300 border-emerald-500/20'
            }`}>
              {node.layer}
            </span>
          )}
        </div>

        {isFolder && isExpanded && node.children && (
          <div className="mt-0.5 border-l border-white/5 ml-3">
            {node.children.map(child => renderTreeNode(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="bg-[#030712] text-slate-100 min-h-screen flex flex-col font-sans overflow-x-hidden relative">
      
      {/* GLOWING AMBIENCE OVERLAYS */}
      <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-gradient-to-b from-blue-500/10 to-transparent rounded-full blur-[120px] pointer-events-none z-0"></div>
      <div className="absolute bottom-10 left-10 w-[400px] h-[400px] bg-gradient-to-t from-indigo-500/10 to-transparent rounded-full blur-[100px] pointer-events-none z-0"></div>
      
      {/* TOP GLOSS BAR HEADER */}
      <header className="h-16 border-b border-blue-500/15 flex items-center justify-between px-6 lg:px-8 bg-[#060c21]/80 backdrop-blur-md sticky top-0 z-50 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-600 to-indigo-700 flex items-center justify-center border border-blue-400/30 neon-glow-blue relative overflow-hidden group">
            <div className="absolute inset-0 bg-white/15 opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <Shield className="text-white fill-blue-200/20" size={20} />
          </div>
          <div>
            <h1 className="text-base font-bold tracking-tight text-white flex items-center gap-2">
              CyberShield <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-400 font-extrabold">AI</span>
              <span className="text-[9px] bg-blue-500/15 text-blue-300 border border-blue-500/30 px-1.5 py-0.2 rounded font-mono uppercase font-medium">SOC v1.2</span>
            </h1>
          </div>
        </div>

        {/* FLOATING GLASS VIEW NAV TABS */}
        <nav className="hidden md:flex items-center gap-1.5 bg-slate-950/40 p-1 rounded-xl border border-blue-500/10">
          <button 
            onClick={() => setActiveView('dashboard')}
            className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-semibold tracking-wide transition-all ${
              activeView === 'dashboard' 
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20' 
                : 'text-slate-400 hover:text-white hover:bg-white/5'
            }`}
            id="tab-dashboard"
          >
            <LayoutDashboard size={14} />
            SOC Terminal
          </button>
          <button 
            onClick={() => setActiveView('mllab')}
            className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-semibold tracking-wide transition-all ${
              activeView === 'mllab' 
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20' 
                : 'text-slate-400 hover:text-white hover:bg-white/5'
            }`}
            id="tab-mllab"
          >
            <Cpu size={14} />
            Model Playground
          </button>
          <button 
            onClick={() => setActiveView('architecture')}
            className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-semibold tracking-wide transition-all ${
              activeView === 'architecture' 
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20' 
                : 'text-slate-400 hover:text-white hover:bg-white/5'
            }`}
            id="tab-architecture"
          >
            <Layers size={14} />
            Code Blueprint
          </button>
        </nav>

        {/* SYSTEM STATUS TELEMETRY */}
        <div className="flex items-center gap-4 text-xs font-mono">
          <div className="hidden sm:flex flex-col items-end text-right">
            <span className="text-white/40 text-[9px] uppercase tracking-wider">System Clock</span>
            <span className="text-blue-300 text-[11px] font-bold tracking-wider">{utcTime || '08:29:02 UTC'}</span>
          </div>
          <div className="h-8 w-[1px] bg-blue-500/15 hidden sm:block"></div>
          <div className="flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/30 px-3 py-1.5 rounded-full">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            <span className="text-emerald-400 font-bold uppercase text-[10px] tracking-wider">SYSTEM SECURE</span>
          </div>
        </div>
      </header>

      {/* MOBILE TAB CONTROLLER */}
      <div className="md:hidden flex bg-[#060c21] border-b border-blue-500/10 p-2 justify-around sticky top-16 z-40">
        <button 
          onClick={() => setActiveView('dashboard')}
          className={`flex-1 py-2 text-xs font-semibold text-center rounded-lg ${activeView === 'dashboard' ? 'bg-blue-600 text-white' : 'text-slate-400'}`}
        >
          SOC Terminal
        </button>
        <button 
          onClick={() => setActiveView('mllab')}
          className={`flex-1 py-2 text-xs font-semibold text-center rounded-lg ${activeView === 'mllab' ? 'bg-blue-600 text-white' : 'text-slate-400'}`}
        >
          ML Playground
        </button>
        <button 
          onClick={() => setActiveView('architecture')}
          className={`flex-1 py-2 text-xs font-semibold text-center rounded-lg ${activeView === 'architecture' ? 'bg-blue-600 text-white' : 'text-slate-400'}`}
        >
          Blueprint
        </button>
      </div>

      {/* MAIN CONTAINER */}
      <main className="flex-1 p-4 lg:p-6 z-10 max-w-7xl mx-auto w-full flex flex-col gap-6 overflow-y-auto">
        
        {/* VIEW 1: ADVANCED SOC DASHBOARD */}
        {activeView === 'dashboard' && (
          <div className="flex flex-col gap-6">
            
            {/* ANIMATED KPI METRIC CARDS */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              
              {/* CARD 1: THREAT INDEX GAUGE CARD */}
              <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden group">
                <div className="absolute top-0 right-0 w-20 h-20 bg-blue-500/10 rounded-full blur-2xl group-hover:bg-blue-500/20 transition-all"></div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-slate-400 text-xs font-semibold uppercase tracking-wider">Active Threat Index</span>
                  <div className="p-1.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-400">
                    <Activity size={14} />
                  </div>
                </div>
                <div className="flex items-end justify-between mt-1">
                  <div>
                    <h3 className="text-2xl font-black tracking-tight text-white font-mono">18.4<span className="text-xs text-slate-500 ml-0.5">/100</span></h3>
                    <span className="text-[10px] text-emerald-400 font-bold uppercase tracking-wider flex items-center gap-1 mt-1">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
                      Low Outlier Level
                    </span>
                  </div>
                  {/* Micro sparkline */}
                  <div className="w-16 h-8 text-emerald-400 opacity-60">
                    <svg viewBox="0 0 50 20" className="w-full h-full">
                      <path d="M0 15 Q 10 5, 20 18 T 40 10 T 50 15" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                    </svg>
                  </div>
                </div>
              </div>

              {/* CARD 2: TELEMETRY STREAM PACKETS */}
              <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden group">
                <div className="absolute top-0 right-0 w-20 h-20 bg-cyan-500/10 rounded-full blur-2xl group-hover:bg-cyan-500/20 transition-all"></div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-slate-400 text-xs font-semibold uppercase tracking-wider">Monitored Telemetries</span>
                  <div className="p-1.5 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 animate-pulse">
                    <Globe size={14} />
                  </div>
                </div>
                <div className="flex items-end justify-between mt-1">
                  <div>
                    <h3 className="text-2xl font-black tracking-tight text-white font-mono">1,204 <span className="text-xs text-cyan-400 font-normal">nodes</span></h3>
                    <span className="text-[10px] text-cyan-300 font-medium font-mono">IP + Device logs synced</span>
                  </div>
                  <span className="text-[10px] text-cyan-400 font-bold bg-cyan-500/15 border border-cyan-500/25 px-1.5 py-0.5 rounded font-mono">
                    ONLINE
                  </span>
                </div>
              </div>

              {/* CARD 3: XGBOOST ENSEMBLE CLASSIFICATION RATE */}
              <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden group">
                <div className="absolute top-0 right-0 w-20 h-20 bg-indigo-500/10 rounded-full blur-2xl group-hover:bg-indigo-500/20 transition-all"></div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-slate-400 text-xs font-semibold uppercase tracking-wider">Supervised Recall</span>
                  <div className="p-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
                    <ShieldCheck size={14} />
                  </div>
                </div>
                <div className="flex items-end justify-between mt-1">
                  <div>
                    <h3 className="text-2xl font-black tracking-tight text-white font-mono">99.41%</h3>
                    <span className="text-[10px] text-indigo-300 font-mono">XGBoost ROC-AUC Index</span>
                  </div>
                  <div className="w-8 h-8 rounded-full border-2 border-indigo-500/20 border-t-indigo-400 animate-spin"></div>
                </div>
              </div>

              {/* CARD 4: ACTIVE DEFENSE ENGINE */}
              <div className="glass-panel rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden border-blue-500/30 shadow-lg shadow-blue-500/5">
                <div className="absolute top-0 right-0 w-20 h-20 bg-emerald-500/10 rounded-full blur-2xl"></div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-slate-400 text-xs font-semibold uppercase tracking-wider">Detection Layer</span>
                  <div className="p-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
                    <Zap size={14} />
                  </div>
                </div>
                <div className="mt-2 space-y-1.5">
                  <div className="flex justify-between items-center text-[10px] font-mono">
                    <span className="text-slate-400">P1: Heuristics</span>
                    <span className="text-emerald-400 font-bold font-sans">Active</span>
                  </div>
                  <div className="flex justify-between items-center text-[10px] font-mono">
                    <span className="text-slate-400">P2: Isolation Forest</span>
                    <span className="text-emerald-400 font-bold font-sans">Active</span>
                  </div>
                  <div className="flex justify-between items-center text-[10px] font-mono">
                    <span className="text-slate-400">P3: XGBoost Classifier</span>
                    <span className="text-emerald-400 font-bold font-sans">Active</span>
                  </div>
                </div>
              </div>

            </div>

            {/* RADAR SCAN & THREAT COMMAND CENTER AREA */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              
              {/* SUSPICIOUS LOGIN REVIEW & INCIDENT CONTROL CENTER */}
              <div className="lg:col-span-2 glass-panel rounded-3xl p-5 flex flex-col relative overflow-hidden min-h-[420px] shadow-2xl border border-rose-500/25 bg-gradient-to-br from-[#0c0e1a]/95 to-[#04060f]/98">
                {/* Threat Status Header Flare */}
                <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-rose-500 to-transparent animate-pulse"></div>

                {reviewState === 'idle' && (
                  <button
                    onClick={() => setReviewState('reviewing')}
                    className="flex-1 flex flex-col items-center justify-center p-6 text-center focus:outline-none group relative cursor-pointer w-full"
                    id="btn-tap-to-review-login"
                    title="Tap to review suspicious login"
                  >
                    {/* Pulsing Alert Rings */}
                    <div className="absolute w-56 h-56 rounded-full bg-rose-500/[0.03] border border-rose-500/10 animate-ping pointer-events-none"></div>
                    <div className="absolute w-40 h-40 rounded-full bg-rose-500/[0.04] border border-rose-500/15 animate-pulse pointer-events-none"></div>

                    {/* Threat Hexagon/Shield Icon */}
                    <div className="w-16 h-16 rounded-full bg-rose-500/10 border border-rose-500/35 flex items-center justify-center mb-6 shadow-xl shadow-rose-500/10 group-hover:bg-rose-500/20 group-hover:border-rose-500/50 transition-all duration-300">
                      <ShieldAlert size={32} className="text-rose-500 animate-pulse" />
                    </div>

                    <h3 className="text-xl font-bold tracking-wide text-rose-500 mb-1 flex items-center gap-2">
                      <span className="w-2 h-2 rounded-full bg-rose-500 animate-ping"></span>
                      🔴 Suspicious Login
                    </h3>
                    
                    <p className="text-sm font-semibold text-slate-300 tracking-wide mb-6">
                      New Device Detected
                    </p>

                    <div className="bg-rose-500/10 group-hover:bg-rose-500/20 border border-rose-500/30 group-hover:border-rose-500/50 text-rose-400 text-xs font-mono font-bold px-6 py-3 rounded-xl transition-all duration-300 uppercase tracking-wider shadow-lg shadow-rose-500/5 animate-pulse group-hover:scale-105">
                      👆 Tap to Review
                    </div>

                    {/* Meta Status bar at the bottom */}
                    <div className="absolute bottom-3 left-1/2 -translate-x-1/2 flex items-center gap-4 text-[10px] font-mono text-slate-500">
                      <span>IP: 185.190.140.12 (Mullvad VPN)</span>
                      <span>•</span>
                      <span>CONFIDENCE: 96.4%</span>
                    </div>
                  </button>
                )}

                {reviewState === 'reviewing' && (
                  <div className="flex-1 flex flex-col justify-between" id="panel-investigation-console">
                    {/* Header */}
                    <div className="flex justify-between items-center pb-3 border-b border-rose-500/15 mb-4">
                      <div>
                        <h3 className="text-sm font-bold tracking-wider uppercase text-rose-400 flex items-center gap-1.5">
                          <ShieldAlert size={14} className="text-rose-400" />
                          Threat Investigation: INC-3891
                        </h3>
                        <p className="text-[10px] text-slate-400 font-mono">Impossible Travel Detected (Redmond ➡️ Munich)</p>
                      </div>
                      <span className="text-[10px] bg-rose-500/20 text-rose-400 font-mono font-bold px-2.5 py-1 rounded-lg border border-rose-500/30">
                        CRITICAL THREAT
                      </span>
                    </div>

                    {/* Content Split Grid */}
                    <div className="grid grid-cols-1 md:grid-cols-12 gap-5 flex-1 items-center">
                      {/* Left: Attributes table */}
                      <div className="md:col-span-7 space-y-2">
                        <div className="bg-slate-950/60 border border-blue-500/10 rounded-xl p-3.5 space-y-2 text-xs font-mono">
                          <div className="flex justify-between border-b border-blue-500/5 pb-1.5">
                            <span className="text-slate-500">TARGET ACCOUNT</span>
                            <span className="text-slate-200 font-semibold">{suspiciousLoginDetails.user}</span>
                          </div>
                          <div className="flex justify-between border-b border-blue-500/5 pb-1.5">
                            <span className="text-slate-500">SOURCE IP ADDRESS</span>
                            <span className="text-rose-400 font-bold">{suspiciousLoginDetails.ip}</span>
                          </div>
                          <div className="flex justify-between border-b border-blue-500/5 pb-1.5">
                            <span className="text-slate-500">REPUTATION / NETWORK</span>
                            <span className="text-amber-400 font-medium">{suspiciousLoginDetails.vpn}</span>
                          </div>
                          <div className="flex justify-between border-b border-blue-500/5 pb-1.5">
                            <span className="text-slate-500">NEW DEVICE INFERRED</span>
                            <span className="text-slate-200">{suspiciousLoginDetails.device}</span>
                          </div>
                          <div className="flex justify-between border-b border-blue-500/5 pb-1.5">
                            <span className="text-slate-500">GEOGRAPHIC REGION</span>
                            <span className="text-slate-200">{suspiciousLoginDetails.location}</span>
                          </div>
                          <div className="flex justify-between border-b border-blue-500/5 pb-1.5">
                            <span className="text-slate-500">PREVIOUS ACTIVE SESSION</span>
                            <span className="text-blue-400">{suspiciousLoginDetails.lastLocation} ({suspiciousLoginDetails.lastTime})</span>
                          </div>
                          <div className="flex justify-between pt-0.5">
                            <span className="text-slate-500 font-semibold">VELOCITY THRESHOLD</span>
                            <span className="text-rose-400 font-bold animate-pulse">{suspiciousLoginDetails.speed}</span>
                          </div>
                        </div>
                      </div>

                      {/* Right: Score Gauge & Threat Control Dial */}
                      <div className="md:col-span-5 flex flex-col items-center justify-center text-center">
                        <div className="relative w-32 h-32 flex items-center justify-center mb-2">
                          {/* Radial Progress Ring */}
                          <svg className="absolute w-full h-full transform -rotate-90">
                            <circle cx="64" cy="64" r="50" stroke="#0f172a" strokeWidth="8" fill="transparent" />
                            <circle cx="64" cy="64" r="50" stroke="#f43f5e" strokeWidth="8" fill="transparent" strokeDasharray="314" strokeDashoffset="12" strokeLinecap="round" className="opacity-80" />
                          </svg>
                          <div className="flex flex-col items-center">
                            <span className="text-3xl font-extrabold text-rose-500 font-sans tracking-tight">{suspiciousLoginDetails.riskScore}%</span>
                            <span className="text-[9px] font-bold text-slate-500 tracking-wider font-mono uppercase">RISK FACTOR</span>
                          </div>
                        </div>
                        <span className="text-[10px] font-semibold text-rose-400 bg-rose-500/10 px-2.5 py-0.5 rounded-full border border-rose-500/20">
                          HIGH-CONFIDENCE ANOMALY
                        </span>
                      </div>
                    </div>

                    {/* Operational Action Footer */}
                    <div className="mt-4 pt-3 border-t border-rose-500/15 flex flex-wrap gap-2 justify-between">
                      <button
                        onClick={() => setReviewState('idle')}
                        className="px-3.5 py-2 rounded-xl text-xs font-bold text-slate-400 hover:text-slate-200 bg-slate-900 border border-slate-800 transition-colors cursor-pointer"
                        id="btn-review-back"
                      >
                        Cancel
                      </button>

                      <div className="flex gap-2">
                        <button
                          onClick={() => {
                            setReviewState('approved');
                            const alertId = `INC-${Math.floor(Math.random() * 1000) + 3000}`;
                            setAlerts(prev => [
                              {
                                id: alertId,
                                time: new Date().toLocaleTimeString(),
                                type: 'Session Approved',
                                desc: `Operator approved new device login for user admin@cybershield.ai from IP ${suspiciousLoginDetails.ip}.`,
                                severity: 'info' as const,
                                score: 10
                              },
                              ...prev
                            ]);
                            setTrainingLogs(prev => [`[INCIDENT RESPONSE] Whitelisted login request from ${suspiciousLoginDetails.ip} (${suspiciousLoginDetails.location})`, ...prev]);
                          }}
                          className="px-3.5 py-2 rounded-xl text-xs font-bold text-emerald-400 bg-emerald-500/10 hover:bg-emerald-500/15 border border-emerald-500/30 hover:border-emerald-500/50 transition-colors flex items-center gap-1.5 cursor-pointer"
                          id="btn-action-approve"
                        >
                          <ShieldCheck size={14} />
                          Approve Safe
                        </button>

                        <button
                          onClick={() => setReviewState('mfa_sent')}
                          className="px-3.5 py-2 rounded-xl text-xs font-bold text-amber-400 bg-amber-500/10 hover:bg-amber-500/15 border border-amber-500/30 hover:border-amber-500/50 transition-colors flex items-center gap-1.5 cursor-pointer"
                          id="btn-action-challenge"
                        >
                          <Lock size={14} />
                          MFA Challenge
                        </button>

                        <button
                          onClick={() => {
                            setReviewState('quarantined');
                            const alertId = `INC-${Math.floor(Math.random() * 1000) + 3000}`;
                            setAlerts(prev => [
                              {
                                id: alertId,
                                time: new Date().toLocaleTimeString(),
                                type: 'Session Terminated',
                                desc: `Emergency Lockdown: Blacklisted IP ${suspiciousLoginDetails.ip} & isolated user session of admin@cybershield.ai due to verified malicious intrusion.`,
                                severity: 'critical' as const,
                                score: 96
                              },
                              ...prev
                            ]);
                            setTrainingLogs(prev => [
                              `[EMERGENCY LOCKDOWN] Revoked active token for admin@cybershield.ai`,
                              `[EMERGENCY LOCKDOWN] Blocked ingress router rules for IP ${suspiciousLoginDetails.ip}`,
                              ...prev
                            ]);
                          }}
                          className="px-4 py-2 rounded-xl text-xs font-bold text-rose-400 bg-rose-500/20 hover:bg-rose-500/25 border border-rose-500/40 hover:border-rose-500/60 transition-colors flex items-center gap-1.5 cursor-pointer shadow-lg shadow-rose-500/10 animate-pulse"
                          id="btn-action-quarantine"
                        >
                          <ShieldAlert size={14} />
                          Quarantine Session
                        </button>
                      </div>
                    </div>
                  </div>
                )}

                {reviewState === 'mfa_sent' && (
                  <div className="flex-1 flex flex-col justify-between" id="panel-mfa-challenge">
                    {/* Header */}
                    <div className="flex justify-between items-center pb-3 border-b border-amber-500/15 mb-4">
                      <div>
                        <h3 className="text-sm font-bold tracking-wider uppercase text-amber-400 flex items-center gap-1.5">
                          <Lock size={14} className="text-amber-400 animate-spin" />
                          Out-of-Band MFA Challenge
                        </h3>
                        <p className="text-[10px] text-slate-400 font-mono">Bypassing automatic device authentication...</p>
                      </div>
                      <span className="text-[10px] bg-amber-500/15 text-amber-400 font-mono font-bold px-2.5 py-1 rounded-lg border border-amber-500/30">
                        AWAITING CODE
                      </span>
                    </div>

                    <div className="flex-1 flex flex-col items-center justify-center text-center p-4">
                      <div className="w-12 h-12 bg-amber-500/10 rounded-full flex items-center justify-center border border-amber-500/30 mb-4">
                        <Activity size={20} className="text-amber-400" />
                      </div>
                      <p className="text-xs text-slate-300 max-w-md mb-4 leading-relaxed font-sans">
                        A verification challenge has been dispatched to the operator's registered hardware authenticator.
                      </p>
                      <div className="bg-slate-950 border border-amber-500/20 p-3 rounded-xl mb-4 font-mono text-xs max-w-sm">
                        <span className="text-slate-500 text-[10px] block uppercase mb-1">Simulated Authenticator Screen</span>
                        <span className="text-lg font-bold text-amber-400 tracking-wider">593 182</span>
                      </div>

                      <div className="flex gap-2 w-full max-w-xs justify-center items-center">
                        <input
                          type="text"
                          value={mfaInput}
                          onChange={(e) => setMfaInput(e.target.value)}
                          placeholder="Enter code..."
                          maxLength={6}
                          className="bg-slate-950 border border-amber-500/20 px-3.5 py-2.5 rounded-xl text-center font-mono font-bold text-white text-sm focus:outline-none focus:border-amber-400/50 w-44"
                          id="mfa-input-field"
                        />
                        <button
                          onClick={() => {
                            if (mfaInput.replace(/\s+/g, '') === '593182') {
                              setReviewState('approved');
                              setMfaStatus('success');
                              const alertId = `INC-${Math.floor(Math.random() * 1000) + 3000}`;
                              setAlerts(prev => [
                                {
                                  id: alertId,
                                  time: new Date().toLocaleTimeString(),
                                  type: 'MFA Verified Login',
                                  desc: `MFA verification passed. Login from IP ${suspiciousLoginDetails.ip} approved by operator challenge response.`,
                                  severity: 'info' as const,
                                  score: 12
                                },
                                ...prev
                              ]);
                              setTrainingLogs(prev => [`[MFA VERIFICATION] Login approved via dynamic challenge matching`, ...prev]);
                            } else {
                              setMfaStatus('failed');
                              setTimeout(() => setMfaStatus('none'), 2000);
                            }
                          }}
                          className="px-4 py-2.5 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-xs rounded-xl transition-colors cursor-pointer"
                          id="btn-submit-mfa"
                        >
                          Verify
                        </button>
                      </div>

                      {mfaStatus === 'failed' && (
                        <p className="text-[10px] font-bold text-rose-500 font-mono mt-2 animate-bounce">
                          ❌ INCORRECT BYPASS CODE - ACCESS BLOCKED
                        </p>
                      )}
                    </div>

                    <div className="mt-4 pt-3 border-t border-amber-500/15 flex justify-between items-center">
                      <button
                        onClick={() => setReviewState('reviewing')}
                        className="px-3 py-1.5 bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200 font-bold text-xs rounded-lg cursor-pointer"
                        id="btn-mfa-back"
                      >
                        Back
                      </button>

                      <button
                        onClick={() => {
                          setReviewState('quarantined');
                          const alertId = `INC-${Math.floor(Math.random() * 1000) + 3000}`;
                          setAlerts(prev => [
                            {
                              id: alertId,
                              time: new Date().toLocaleTimeString(),
                              type: 'Lockdown on Fail',
                              desc: `Security lockdown initiated after operator manually triggered termination during MFA challenge sequence for IP ${suspiciousLoginDetails.ip}.`,
                              severity: 'critical' as const,
                              score: 98
                            },
                            ...prev
                          ]);
                          setTrainingLogs(prev => [`[INCIDENT RESPONSE] Aborted login challenge & blocked session`, ...prev]);
                        }}
                        className="px-3.5 py-1.5 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 hover:border-rose-500/50 font-bold text-xs rounded-lg cursor-pointer transition-all"
                        id="btn-mfa-abort"
                      >
                        Abort & Block
                      </button>
                    </div>
                  </div>
                )}

                {reviewState === 'approved' && (
                  <div className="flex-1 flex flex-col justify-between" id="panel-review-approved">
                    <div className="flex-1 flex flex-col items-center justify-center text-center p-6">
                      <div className="w-16 h-16 rounded-full bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center mb-5 shadow-lg shadow-emerald-500/10">
                        <ShieldCheck size={32} className="text-emerald-400" />
                      </div>
                      <h4 className="text-lg font-bold text-emerald-400 mb-2">Device Whitelisted & Approved</h4>
                      <p className="text-xs text-slate-400 max-w-sm mb-6 leading-relaxed">
                        The device credentials and network vector from <span className="text-slate-200 font-mono font-bold">{suspiciousLoginDetails.ip}</span> has been logged into the whitelist vault. Subsequent entries from this profile will bypass primary anomaly blocks.
                      </p>

                      <button
                        onClick={() => {
                          setReviewState('idle');
                          setMfaInput('');
                        }}
                        className="px-4 py-2 bg-emerald-500/10 hover:bg-emerald-500/15 border border-emerald-500/20 hover:border-emerald-500/40 text-emerald-400 text-xs font-mono font-bold rounded-xl transition-all uppercase cursor-pointer"
                        id="btn-reset-approved"
                      >
                        Reset Demo Flow
                      </button>
                    </div>
                  </div>
                )}

                {reviewState === 'quarantined' && (
                  <div className="flex-1 flex flex-col justify-between" id="panel-review-quarantined">
                    <div className="flex-1 flex flex-col items-center justify-center text-center p-6">
                      <div className="w-16 h-16 rounded-full bg-rose-500/10 border border-rose-500/30 flex items-center justify-center mb-5 shadow-lg shadow-rose-500/10 animate-pulse">
                        <Lock size={32} className="text-rose-400" />
                      </div>
                      <h4 className="text-lg font-bold text-rose-500 mb-2">Threat Contained & Session Terminated</h4>
                      <p className="text-xs text-slate-400 max-w-sm mb-6 leading-relaxed">
                        A real-time lockdown signal was successfully broadcast. Active token registries for user <span className="text-slate-200 font-mono font-bold">admin@cybershield.ai</span> was terminated, and host <span className="text-rose-400 font-mono font-bold">{suspiciousLoginDetails.ip}</span> has been permanently banned from the API ingress gateways.
                      </p>

                      <button
                        onClick={() => {
                          setReviewState('idle');
                          setMfaInput('');
                        }}
                        className="px-4 py-2 bg-rose-500/10 hover:bg-rose-500/15 border border-rose-500/20 hover:border-rose-500/40 text-rose-400 text-xs font-mono font-bold rounded-xl transition-all uppercase cursor-pointer"
                        id="btn-reset-quarantined"
                      >
                        Reset Demo Flow
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* SECURITY INCIDENT COMMAND FEED */}
              <div className="glass-panel rounded-3xl p-5 flex flex-col h-[420px] shadow-2xl relative">
                <div className="flex justify-between items-center mb-3">
                  <h3 className="text-sm font-bold tracking-wider uppercase text-slate-300 flex items-center gap-2">
                    <ShieldAlert size={14} className="text-rose-500 animate-pulse" />
                    Live Incidents Inbox
                  </h3>
                  <span className="text-[9px] bg-rose-500/15 text-rose-400 border border-rose-500/35 font-mono font-bold px-2 py-0.5 rounded">
                    {alerts.length} ALERTS
                  </span>
                </div>

                {/* FAST SIMULATION TRIGGER IN BOX */}
                <form onSubmit={handleAlertInject} className="mb-3.5">
                  <div className="flex gap-1.5">
                    <input 
                      type="text"
                      value={customAlertText}
                      onChange={(e) => setCustomAlertText(e.target.value)}
                      placeholder="Inject custom firewall warning..."
                      className="flex-1 bg-slate-950/70 border border-blue-500/15 p-2 rounded-lg text-[11px] font-mono focus:outline-none focus:border-blue-400/50 text-white placeholder:text-slate-600"
                      id="input-inject-threat"
                    />
                    <select 
                      value={customAlertSeverity} 
                      onChange={(e: any) => setCustomAlertSeverity(e.target.value)}
                      className="bg-slate-950/70 border border-blue-500/15 px-1 rounded-lg text-[10px] font-mono text-slate-300"
                      id="select-inject-severity"
                    >
                      <option value="critical">Crit</option>
                      <option value="warning">Warn</option>
                      <option value="info">Info</option>
                    </select>
                    <button 
                      type="submit"
                      className="px-2.5 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg transition-colors flex items-center gap-1 shrink-0"
                      id="btn-inject-threat"
                    >
                      Post
                    </button>
                  </div>
                </form>

                {/* INCIDENTS VERTICAL LIST */}
                <div className="flex-1 overflow-y-auto pr-1 space-y-2.5">
                  <AnimatePresence initial={false}>
                    {alerts.map((alert) => (
                      <motion.div
                        key={alert.id}
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, height: 0 }}
                        className={`p-3 rounded-xl border relative overflow-hidden transition-all ${
                          alert.severity === 'critical' 
                            ? 'bg-rose-500/5 border-rose-500/20 hover:border-rose-500/40 shadow-lg shadow-rose-500/5' 
                            : alert.severity === 'warning'
                            ? 'bg-amber-500/5 border-amber-500/20 hover:border-amber-500/40'
                            : 'bg-blue-500/5 border-blue-500/20'
                        }`}
                        id={`alert-card-${alert.id}`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className={`text-[9px] font-mono font-bold ${
                            alert.severity === 'critical' ? 'text-rose-400' : 'text-amber-400'
                          }`}>
                            {alert.id} // {alert.type.toUpperCase()}
                          </span>
                          <span className="text-[8px] font-mono text-slate-500">{alert.time}</span>
                        </div>
                        <p className="text-[11px] text-slate-200 leading-relaxed font-sans font-medium">{alert.desc}</p>
                        
                        <div className="mt-1.5 flex justify-between items-center text-[9px] font-mono text-slate-500">
                          <span>Heuristic Severity Index:</span>
                          <span className={alert.severity === 'critical' ? 'text-rose-400 font-bold' : 'text-amber-400'}>
                            {alert.score}% ANOMALY
                          </span>
                        </div>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </div>
              </div>

            </div>

            {/* REAL-TIME FEATURE DATA RECENT ACTIVITY STREAM */}
            <div className="glass-panel rounded-3xl p-5 shadow-2xl relative">
              <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-3 border-b border-blue-500/10 pb-4 mb-4">
                <div>
                  <h3 className="text-sm font-bold tracking-wider uppercase text-slate-300 flex items-center gap-2">
                    <Terminal size={14} className="text-cyan-400" />
                    Live Telemetry Evaluation Pipeline Ingestion Stream
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Every incoming financial layout event triggers dynamic correlation across device fingerprints, browser user agent classes, and geolocation coordinates.
                  </p>
                </div>
                <div className="flex gap-2 shrink-0">
                  <div className="flex items-center gap-1.5 text-[10px] bg-emerald-500/10 border border-emerald-500/30 px-2.5 py-1 rounded text-emerald-400 font-mono font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                    IFOREST ONLINE
                  </div>
                  <div className="flex items-center gap-1.5 text-[10px] bg-blue-500/10 border border-blue-500/30 px-2.5 py-1 rounded text-blue-400 font-mono font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse"></span>
                    XGBOOST CORE ONLINE
                  </div>
                </div>
              </div>

              {/* HORIZONTAL SCROLL / RESPONSIVE TABLE FOR LIVE EVENTS */}
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse font-mono text-xs text-slate-300">
                  <thead>
                    <tr className="border-b border-blue-500/5 text-slate-400 font-sans font-semibold">
                      <th className="py-2.5 px-2">TX_ID</th>
                      <th className="py-2.5 px-2">INGEST_TIME</th>
                      <th className="py-2.5 px-2">CLIENT_IP</th>
                      <th className="py-2.5 px-2">GEOLOCATION</th>
                      <th className="py-2.5 px-2">AMOUNT</th>
                      <th className="py-2.5 px-2">BROWSER_AGENT</th>
                      <th className="py-2.5 px-2">SECURITY_FLAGS</th>
                      <th className="py-2.5 px-2 text-right">MODEL_DECISION</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-blue-500/5">
                    <AnimatePresence initial={false}>
                      {liveStream.map((item) => (
                        <motion.tr 
                          key={item.id}
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: 'auto' }}
                          className="hover:bg-blue-500/5 transition-colors group"
                          id={`tx-row-${item.id}`}
                        >
                          <td className="py-3 px-2 text-blue-400 font-bold font-mono group-hover:text-blue-300">{item.id}</td>
                          <td className="py-3 px-2 text-slate-500">{item.time}</td>
                          <td className="py-3 px-2 text-slate-300 font-mono">{item.ip}</td>
                          <td className="py-3 px-2 text-slate-300 font-mono">{item.country}</td>
                          <td className="py-3 px-2 text-slate-200 font-bold">${item.amount.toLocaleString()}</td>
                          <td className="py-3 px-2 text-slate-400">{item.browser}</td>
                          <td className="py-3 px-2">
                            <div className="flex gap-1">
                              {item.vpn && (
                                <span className="bg-amber-500/10 text-amber-400 border border-amber-500/20 px-1 rounded text-[9px] uppercase font-bold">
                                  VPN
                                </span>
                              )}
                              {item.deviceChange && (
                                <span className="bg-purple-500/10 text-purple-400 border border-purple-500/20 px-1 rounded text-[9px] uppercase font-bold">
                                  NEW_DEV
                                </span>
                              )}
                              {!item.vpn && !item.deviceChange && (
                                <span className="text-slate-600 font-sans text-[10px]">—</span>
                              )}
                            </div>
                          </td>
                          <td className="py-3 px-2 text-right">
                            <span className={`px-2 py-0.5 rounded font-bold text-[10px] inline-block ${
                              item.decision === 'HIGH_RISK' 
                                ? 'bg-rose-500/15 text-rose-400 border border-rose-500/25 font-semibold text-rose-300' 
                                : item.decision === 'SUSPICIOUS'
                                ? 'bg-amber-500/15 text-amber-400 border border-amber-500/25 font-semibold text-amber-300'
                                : 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/25 font-semibold text-emerald-300'
                            }`} id={`decision-${item.id}`}>
                              {item.decision} ({item.anomalyScore}%)
                            </span>
                          </td>
                        </motion.tr>
                      ))}
                    </AnimatePresence>
                  </tbody>
                </table>
              </div>
            </div>

          </div>
        )}

        {/* VIEW 2: MODEL TRAINING LAB & INTERACTIVE EVALUATION PLAYGROUND */}
        {activeView === 'mllab' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            {/* LEFT COLUMN: TRAIN ML MODELS CONTROL DESK */}
            <div className="lg:col-span-4 flex flex-col gap-6">
              
              <div className="glass-panel rounded-3xl p-5 flex flex-col shadow-xl">
                <h3 className="text-sm font-bold tracking-wider uppercase text-slate-300 mb-2 flex items-center gap-2">
                  <Cpu size={14} className="text-indigo-400" />
                  Model Pipeline Training desk
                </h3>
                <p className="text-xs text-slate-400 mb-4">
                  Run Unsupervised (Isolation Forest) and Supervised (XGBoost Classifier) model fits dynamically on processed log directories.
                </p>

                {/* Training Actions */}
                <div className="p-4 rounded-2xl bg-slate-950/50 border border-blue-500/10 space-y-4">
                  <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400 font-semibold uppercase">Dataset Size:</span>
                    <span className="text-slate-200 font-mono">1,200 samples</span>
                  </div>
                  <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400 font-semibold uppercase">Model Targets:</span>
                    <span className="text-slate-200 font-mono">Is_Fraud (0 / 1)</span>
                  </div>

                  <button 
                    onClick={runModelTraining}
                    disabled={isTraining}
                    className="w-full py-3 bg-indigo-600 hover:bg-indigo-500 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition-all shadow-md disabled:opacity-50"
                    id="btn-trigger-training"
                  >
                    <RefreshCw size={13} className={isTraining ? 'animate-spin' : ''} />
                    {isTraining ? 'Running Model Compilation...' : '🚀 Train & Serialize ML Models'}
                  </button>
                </div>

                {/* Progress bar */}
                {isTraining && (
                  <div className="mt-4 space-y-1.5">
                    <div className="flex justify-between text-[10px] font-mono text-indigo-400">
                      <span>Model fitting progress:</span>
                      <span>{trainingProgress}%</span>
                    </div>
                    <div className="w-full h-1.5 bg-slate-900 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-gradient-to-r from-blue-500 to-indigo-500 transition-all duration-300"
                        style={{ width: `${trainingProgress}%` }}
                      ></div>
                    </div>
                  </div>
                )}
              </div>

              {/* TRAILING ML SYSTEM LOGS TERMINAL */}
              <div className="glass-panel rounded-3xl p-5 flex-1 flex flex-col min-h-[250px]">
                <span className="text-[10px] uppercase font-mono tracking-widest text-slate-400 block mb-2">
                  Training Log Terminal
                </span>
                <div className="flex-1 bg-black text-emerald-400 p-4 rounded-xl border border-blue-500/10 font-mono text-[10px] overflow-y-auto max-h-[250px] leading-relaxed space-y-1 select-text">
                  {trainingLogs.map((log, i) => (
                    <div key={i} className="whitespace-pre-wrap">{log}</div>
                  ))}
                  {isTraining && (
                    <div className="text-white/40 animate-pulse mt-1">Pipeline executing training iterations... ⚡</div>
                  )}
                </div>
              </div>

            </div>

            {/* RIGHT COLUMN: HIGH FIDELITY CLASSIFIER PLAYGROUND */}
            <div className="lg:col-span-8 glass-panel rounded-3xl p-6 shadow-2xl flex flex-col justify-between">
              
              <div>
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <h3 className="text-sm font-bold tracking-wider uppercase text-slate-300 flex items-center gap-2">
                      <Sliders size={14} className="text-cyan-400" />
                      Live Threat Classifier Playground
                    </h3>
                    <p className="text-xs text-slate-400 mt-1">
                      Configure individual security features and submit them directly to loaded Isolation Forest and XGBoost ensembles.
                    </p>
                  </div>
                  <span className="text-[9px] bg-cyan-500/15 text-cyan-400 border border-cyan-500/35 font-mono px-2 py-0.5 rounded uppercase">
                    API Compatible Endpoint
                  </span>
                </div>

                {/* FORM SLIDERS & OPTIONS GRID */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-4">
                  
                  <div className="space-y-4">
                    {/* Amount */}
                    <div className="space-y-1.5">
                      <div className="flex justify-between text-xs font-mono">
                        <span className="text-slate-400 font-bold uppercase">Transaction Amount ($)</span>
                        <span className="text-white font-bold">${playAmount.toLocaleString()}</span>
                      </div>
                      <input 
                        type="range" 
                        min="5" 
                        max="50000" 
                        step="50"
                        value={playAmount}
                        onChange={(e) => setPlayAmount(parseInt(e.target.value))}
                        className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                        id="slider-amount"
                      />
                    </div>

                    {/* Login Frequency */}
                    <div className="space-y-1.5">
                      <div className="flex justify-between text-xs font-mono">
                        <span className="text-slate-400 font-bold uppercase">Login Frequency (User Logs)</span>
                        <span className="text-white font-bold">{playLoginFreq} times</span>
                      </div>
                      <input 
                        type="range" 
                        min="1" 
                        max="30" 
                        value={playLoginFreq}
                        onChange={(e) => setPlayLoginFreq(parseInt(e.target.value))}
                        className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                        id="slider-login-freq"
                      />
                    </div>

                    {/* VPN & Device Flags */}
                    <div className="grid grid-cols-2 gap-3 pt-2">
                      <button 
                        onClick={() => setPlayVpn(!playVpn)}
                        className={`py-3 rounded-xl border text-xs font-mono font-bold transition-all ${
                          playVpn 
                            ? 'bg-amber-500/15 border-amber-500/40 text-amber-400' 
                            : 'bg-slate-950/40 border-slate-900 text-slate-500'
                        }`}
                        type="button"
                        id="toggle-vpn"
                      >
                        VPN Active: {playVpn ? 'YES' : 'NO'}
                      </button>
                      <button 
                        onClick={() => setPlayDevice(!playDevice)}
                        className={`py-3 rounded-xl border text-xs font-mono font-bold transition-all ${
                          playDevice 
                            ? 'bg-purple-500/15 border-purple-500/40 text-purple-400' 
                            : 'bg-slate-950/40 border-slate-900 text-slate-500'
                        }`}
                        type="button"
                        id="toggle-device"
                      >
                        Device Change: {playDevice ? 'YES' : 'NO'}
                      </button>
                    </div>

                  </div>

                  <div className="space-y-4">
                    
                    {/* Country origin and Browser Selectors */}
                    <div className="grid grid-cols-2 gap-3">
                      <div className="space-y-1.5">
                        <label className="text-[10px] uppercase font-mono tracking-wider font-bold text-slate-400">Origin Country</label>
                        <select 
                          value={playCountry} 
                          onChange={(e) => setPlayCountry(e.target.value)}
                          className="w-full bg-slate-950 border border-blue-500/10 p-2.5 rounded-xl text-xs font-mono text-slate-200"
                          id="select-country"
                        >
                          <option value="US">United States (US)</option>
                          <option value="DE">Germany (DE)</option>
                          <option value="RU">Russia (RU)</option>
                          <option value="CN">China (CN)</option>
                          <option value="UA">Ukraine (UA)</option>
                          <option value="UK">United Kingdom (UK)</option>
                        </select>
                      </div>

                      <div className="space-y-1.5">
                        <label className="text-[10px] uppercase font-mono tracking-wider font-bold text-slate-400">User Agent</label>
                        <select 
                          value={playBrowser} 
                          onChange={(e) => setPlayBrowser(e.target.value)}
                          className="w-full bg-slate-950 border border-blue-500/10 p-2.5 rounded-xl text-xs font-mono text-slate-200"
                          id="select-browser"
                        >
                          <option value="Chrome">Chrome browser</option>
                          <option value="Safari">Safari desktop</option>
                          <option value="Firefox">Firefox Mozilla</option>
                          <option value="Python-Requests">Python requests</option>
                          <option value="Nmap">Nmap vulnerability scan</option>
                        </select>
                      </div>
                    </div>

                    {/* Time Hour */}
                    <div className="space-y-1.5">
                      <div className="flex justify-between text-xs font-mono">
                        <span className="text-slate-400 font-bold uppercase">Time of Day (Hour)</span>
                        <span className="text-white font-bold">{playTime}:00 UTC</span>
                      </div>
                      <input 
                        type="range" 
                        min="0" 
                        max="23" 
                        value={playTime}
                        onChange={(e) => setPlayTime(parseInt(e.target.value))}
                        className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                        id="slider-time"
                      />
                    </div>

                    {/* Failed Logins */}
                    <div className="space-y-1.5">
                      <div className="flex justify-between text-xs font-mono">
                        <span className="text-slate-400 font-bold uppercase">Failed Logins Detected</span>
                        <span className="text-white font-bold">{playFailed} failures</span>
                      </div>
                      <input 
                        type="range" 
                        min="0" 
                        max="10" 
                        value={playFailed}
                        onChange={(e) => setPlayFailed(parseInt(e.target.value))}
                        className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                        id="slider-failed-logins"
                      />
                    </div>

                  </div>

                </div>

                <button 
                  onClick={calculateInference}
                  disabled={evalResult.isCalculating}
                  className="w-full py-3.5 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white font-black text-xs uppercase tracking-widest rounded-xl transition-all shadow-lg shadow-blue-500/10 mt-6 flex items-center justify-center gap-2"
                  id="btn-evaluate"
                >
                  {evalResult.isCalculating ? (
                    <>
                      <div className="w-4 h-4 rounded-full border-2 border-white/20 border-t-white animate-spin"></div>
                      Executing Inference Matrices...
                    </>
                  ) : (
                    <>
                      <Shield className="fill-white/10" size={14} />
                      Submit Threat Vector to Model Pipeline
                    </>
                  )}
                </button>
              </div>

              {/* MODEL DIAGNOSTIC EVALUATION REPORT */}
              <div className="mt-8 border-t border-blue-500/10 pt-6">
                <span className="text-xs font-bold tracking-wider uppercase text-slate-400 block mb-4">
                  Assessment Diagnostics Outputs
                </span>
                
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  
                  {/* METRIC 1: ANOMALY SCORE */}
                  <div className="p-4 rounded-2xl bg-slate-950/40 border border-blue-500/10 text-center relative group">
                    <span className="text-[10px] text-slate-400 uppercase font-mono tracking-wider block mb-1">Isolation Forest Anomaly Score</span>
                    <h4 className="text-2xl font-black font-mono text-cyan-400">
                      {evalResult.anomalyScore}
                      <span className="text-[10px] text-slate-500 font-normal">/100</span>
                    </h4>
                    <span className="text-[9px] text-slate-500 font-mono block mt-1">Unsupervised Isolation</span>
                  </div>

                  {/* METRIC 2: FRAUD PROBABILITY */}
                  <div className="p-4 rounded-2xl bg-slate-950/40 border border-blue-500/10 text-center">
                    <span className="text-[10px] text-slate-400 uppercase font-mono tracking-wider block mb-1">XGBoost Fraud Prob</span>
                    <h4 className="text-2xl font-black font-mono text-indigo-400">
                      {(evalResult.fraudProbability * 100).toFixed(1)}%
                    </h4>
                    <span className="text-[9px] text-slate-500 font-mono block mt-1">Supervised Gradient</span>
                  </div>

                  {/* METRIC 3: MODEL CONFIDENCE */}
                  <div className="p-4 rounded-2xl bg-slate-950/40 border border-blue-500/10 text-center">
                    <span className="text-[10px] text-slate-400 uppercase font-mono tracking-wider block mb-1">Model Accuracy confidence</span>
                    <h4 className="text-2xl font-black font-mono text-blue-400">
                      {evalResult.confidence}%
                    </h4>
                    <span className="text-[9px] text-slate-500 font-mono block mt-1">Classification Fidelity</span>
                  </div>

                  {/* METRIC 4: COMBINED DECISION */}
                  <div className={`p-4 rounded-2xl text-center border flex flex-col justify-center items-center ${
                    evalResult.decision === 'HIGH_RISK' 
                      ? 'bg-rose-500/10 border-rose-500/30' 
                      : evalResult.decision === 'SUSPICIOUS'
                      ? 'bg-amber-500/10 border-amber-500/30'
                      : 'bg-emerald-500/10 border-emerald-500/30'
                  }`}>
                    <span className="text-[10px] text-slate-400 uppercase font-mono tracking-wider block mb-1">Evaluation Decision</span>
                    <h4 className={`text-base font-black tracking-tight uppercase ${
                      evalResult.decision === 'HIGH_RISK' ? 'text-rose-400' : evalResult.decision === 'SUSPICIOUS' ? 'text-amber-400' : 'text-emerald-400'
                    }`} id="evaluation-decision-output">
                      {evalResult.decision}
                    </h4>
                    <span className="text-[9px] text-slate-500 font-mono block mt-1">Ensemble Decision</span>
                  </div>

                </div>
              </div>

            </div>

          </div>
        )}

        {/* VIEW 3: SYSTEM SPECIFICATIONS & DECOUPLED CLEAN ARCHITECTURE BLUEPRINT */}
        {activeView === 'architecture' && (
          <div className="flex flex-col gap-6">
            
            {/* ALERT SPECIFICATION METADATA BOX */}
            <div className="glass-panel rounded-3xl p-6 shadow-xl">
              <h3 className="text-sm font-bold tracking-wider uppercase text-slate-300 mb-2">
                🔒 Clean Architecture Design Boundaries
              </h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                CyberShield AI implements high decoupled software boundaries to separate heuristic calculations and model predictions from outer REST frameworks or database libraries. Outer circles (APIs, Database engines, ML framework serialized models) can only refer inwards towards the Domain rules. Domain rules have zero external package import baggage.
              </p>

              {/* CORE LAYER BLOCKS */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6">
                
                <div className="p-4 bg-indigo-500/5 rounded-2xl border border-indigo-500/20 relative group">
                  <div className="flex items-center gap-2 text-indigo-300 font-bold text-xs uppercase mb-1.5 font-mono">
                    <Layers size={13} />
                    1. Domain Core
                  </div>
                  <p className="text-[11px] text-slate-400 leading-relaxed">
                    Pure dataclasses completely isolated from network frameworks, database ORMs, or training utilities. E.g. alerts models and event logs records.
                  </p>
                </div>

                <div className="p-4 bg-purple-500/5 rounded-2xl border border-purple-500/20 relative group">
                  <div className="flex items-center gap-2 text-purple-300 font-bold text-xs uppercase mb-1.5 font-mono">
                    <Shield size={13} />
                    2. Use Cases Layer
                  </div>
                  <p className="text-[11px] text-slate-400 leading-relaxed">
                    Implements core operational sequences, such as orchestrating real-time impossible travel geo checks and scoring threat weights.
                  </p>
                </div>

                <div className="p-4 bg-amber-500/5 rounded-2xl border border-amber-500/20 relative group">
                  <div className="flex items-center gap-2 text-amber-300 font-bold text-xs uppercase mb-1.5 font-mono">
                    <Database size={13} />
                    3. Adapters Layer
                  </div>
                  <p className="text-[11px] text-slate-400 leading-relaxed">
                    Exposes gateways translating external inputs into pure entities. Gateways abstract SQLite, PostgreSQL schemas, and scikit-learn fits.
                  </p>
                </div>

                <div className="p-4 bg-cyan-500/5 rounded-2xl border border-cyan-500/20 relative group">
                  <div className="flex items-center gap-2 text-cyan-300 font-bold text-xs uppercase mb-1.5 font-mono">
                    <Terminal size={13} />
                    4. Infrastructure
                  </div>
                  <p className="text-[11px] text-slate-400 leading-relaxed">
                    FastAPI server instances, SQLAlchemy connection pools, actual fitted models joblibs binaries, and Streamlit client dashboards.
                  </p>
                </div>

              </div>
            </div>

            {/* LOWER CODE DIRECTORY SECTION (SATISFYING BOTH SIDEBAR REQUIREMENTS DECOUPLED) */}
            <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
              
              {/* INTERACTIVE FILE DIRECTORY TREE (LEFT 4 COLUMNS) */}
              <div className="md:col-span-4 glass-panel rounded-3xl p-5 flex flex-col h-[520px] shadow-xl">
                <span className="text-[10px] uppercase font-mono tracking-widest text-slate-400 block mb-3">
                  Workspace Files Directory
                </span>
                <div className="flex-1 bg-black/40 p-3 rounded-2xl border border-blue-500/10 overflow-y-auto font-mono">
                  {renderTreeNode(fileSystem)}
                </div>
              </div>

              {/* NODE DETAILS VIEW PANEL (RIGHT 8 COLUMNS) */}
              <div className="md:col-span-8 glass-panel rounded-3xl p-6 shadow-xl flex flex-col justify-between h-[520px]">
                <div>
                  <div className="flex justify-between items-center mb-4 border-b border-blue-500/10 pb-3">
                    <h3 className="text-xs font-mono uppercase tracking-wider text-cyan-400 flex items-center gap-1">
                      <FileCode2 size={13} />
                      /{selectedNode.path}
                    </h3>
                    {selectedNode.layer && (
                      <span className="text-[9px] bg-blue-500/10 text-blue-300 border border-blue-500/20 px-2 py-0.5 rounded font-mono font-bold">
                        {selectedNode.layer.toUpperCase()} LAYER
                      </span>
                    )}
                  </div>

                  <p className="text-sm text-slate-200 font-medium leading-relaxed mb-4">
                    {selectedNode.description}
                  </p>

                  {selectedNode.details && (
                    <div className="bg-slate-950/80 p-4 rounded-2xl border border-blue-500/10">
                      <span className="text-[10px] uppercase font-mono text-slate-400 block mb-2">Module Role & Scope Specifications</span>
                      <p className="text-xs font-mono text-slate-300 leading-relaxed">
                        {selectedNode.details}
                      </p>
                    </div>
                  )}
                </div>

                <div className="grid grid-cols-2 gap-4 mt-4 text-xs font-mono border-t border-blue-500/10 pt-4">
                  <div className="bg-slate-950/40 p-3.5 rounded-xl border border-blue-500/5">
                    <span className="text-[9px] text-slate-500 block">NODE_TYPE</span>
                    <span className="text-slate-200 capitalize font-bold">{selectedNode.type}</span>
                  </div>
                  <div className="bg-slate-950/40 p-3.5 rounded-xl border border-blue-500/5">
                    <span className="text-[9px] text-slate-500 block">COUPLING_STATUS</span>
                    <span className="text-emerald-400 font-bold">Strictly Decoupled Interface</span>
                  </div>
                </div>

              </div>

            </div>

          </div>
        )}

      </main>

      {/* SYSTEM OPERATIONS FOOTER METADATA */}
      <footer className="h-10 border-t border-blue-500/15 bg-[#050b1d] px-6 lg:px-8 flex items-center justify-between text-[10px] text-slate-500 font-mono mt-auto relative z-10 shadow-inner">
        <div className="flex gap-6">
          <span className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400"></span>
            LATENCY: 12ms
          </span>
          <span className="hidden sm:inline">Uptime: 232.5h</span>
        </div>
        <div className="flex gap-6 uppercase">
          <span>CLEAN ARCHITECTURE STATUS: 100% EXCELLENCE</span>
          <span className="text-cyan-400/80">● Powered by XGBoost & Isolation Forest</span>
        </div>
      </footer>

    </div>
  );
}
