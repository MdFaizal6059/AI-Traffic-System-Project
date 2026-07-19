import React, { useState, useEffect, useMemo } from 'react';
import { 
  Activity, AlertTriangle, Map, Settings, ShieldAlert, Send, Cpu, 
  BarChart3, FileText, PlusCircle, UserCheck, RefreshCw, X, 
  ChevronRight, Info, MapPin, CloudRain, TrendingUp, Bot, Database
} from 'lucide-react';
import { DISTRICT_SNAPSHOTS, INCIDENTS, HOTSPOTS, ENFORCEMENT_METRICS, MONTHLY_TREND } from './data';
import { CommandCenterState, ForecastHorizon, CitizenReport, TrafficIncident, SmartSignalPlan } from './types';
import { queryTrafficAssistant } from './gemini';

// Dynamic raw loading of base64 logo via Vite raw import
import base64LogoRaw from '../base64_logo.txt?raw';
const BASE64_LOGO = base64LogoRaw.trim();

export default function App() {
  // App states
  const [selectedDistrict, setSelectedDistrict] = useState<string>("Chennai");
  const [horizon, setHorizon] = useState<ForecastHorizon>("30 mins");
  const [scenario, setScenario] = useState<"normal" | "evening_peak" | "heavy_rain" | "festival_event">("evening_peak");
  const [currentTab, setCurrentTab] = useState<string>("command");
  const [citizenReports, setCitizenReports] = useState<CitizenReport[]>([]);
  const [apiKey, setApiKey] = useState<string>(() => localStorage.getItem("GEMINI_API_KEY") || "");
  const [showApiKeySettings, setShowApiKeySettings] = useState<boolean>(false);
  
  // Chat console states
  const [isChatOpen, setIsChatOpen] = useState<boolean>(false);
  const [chatMessage, setChatMessage] = useState<string>("");
  const [chatHistory, setChatHistory] = useState<Array<{ role: "user" | "assistant", content: string }>>([
    { role: "assistant", content: "Hello! I am TN Traffic AI Assistant. How can I help you manage traffic networks today?" }
  ]);
  const [isChatLoading, setIsChatLoading] = useState<boolean>(false);
  
  // Citizen Form state
  const [formType, setFormType] = useState<any>("accident");
  const [formDistrict, setFormDistrict] = useState<string>("Chennai");
  const [formSeverity, setFormSeverity] = useState<any>("high");
  const [formRoad, setFormRoad] = useState<string>("GST Road near Tambaram");
  const [formDesc, setFormDesc] = useState<string>("Two-wheeler crash with lane blockage near signal.");
  const [formAck, setFormAck] = useState<string>("");

  // Executive Role filter state
  const [executiveRole, setExecutiveRole] = useState<"minister" | "commissioner" | "district_collector">("minister");

  // Local clock state
  const [currentTime, setCurrentTime] = useState<Date>(new Date());
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  // Sync API Key to localStorage
  const handleSaveApiKey = (val: string) => {
    setApiKey(val);
    localStorage.setItem("GEMINI_API_KEY", val);
  };

  // Generate dynamic operational state based on dashboard controls
  const state: CommandCenterState = useMemo(() => {
    const scenarioBump = {
      normal: 0,
      evening_peak: 9,
      heavy_rain: 13,
      festival_event: 16
    }[scenario];

    const rainBump = scenario === "heavy_rain" ? 18 : scenario === "festival_event" ? 4 : 0;
    const eventBump = scenario === "festival_event" ? 12 : 0;

    const clamp = (val: number, min = 0, max = 100) => Math.max(min, Math.min(max, Math.round(val)));

    // 1. Calculate adjusted districts
    const districts = DISTRICT_SNAPSHOTS.map(d => {
      return {
        ...d,
        congestion_index: clamp(d.congestion_index + scenarioBump + eventBump / 2),
        average_travel_time_min: parseFloat((d.average_travel_time_min + (scenarioBump * 0.42) + (eventBump * 0.3)).toFixed(1)),
        road_risk_score: clamp(d.road_risk_score + scenarioBump * 0.35 + rainBump * 0.25),
        incident_count: d.incident_count + Math.round(scenarioBump * 1.8) + eventBump,
        fatality_risk_score: clamp(d.fatality_risk_score + scenarioBump * 0.3 + rainBump * 0.25),
        emergency_response_time_min: parseFloat((d.emergency_response_time_min + scenarioBump * 0.16 + rainBump * 0.05).toFixed(1)),
        rain_impact_score: clamp(d.rain_impact_score + rainBump),
      };
    });

    const selected = districts.find(d => d.district === selectedDistrict) || districts[0];

    // 2. Generate active incidents for selected district
    const districtIncidents = INCIDENTS.filter(i => i.district === selectedDistrict);
    const activeCitizenReports = citizenReports.filter(r => r.district === selectedDistrict);
    const citizenIncidents: TrafficIncident[] = activeCitizenReports.map((r, index) => ({
      incident_id: `CIT-${Date.now()}-${index}`,
      incident_type: r.report_type,
      district: r.district,
      road: r.road,
      severity: r.severity,
      status: "new",
      reported_at: r.created_at,
      location: selected.coordinates,
      estimated_clearance_min: r.severity === "low" || r.severity === "moderate" ? 18 : 36,
      casualties_risk: r.report_type === "accident" ? 72 : 24,
    }));

    const allIncidents = [...citizenIncidents, ...districtIncidents];

    // 3. Congestion prediction
    const horizonFactors = {
      "15 mins": 1.04,
      "30 mins": 1.09,
      "1 hour": 1.14,
      "24 hours": 0.96
    };
    const factor = horizonFactors[horizon] || 1.0;
    const weatherPressure = scenario === "heavy_rain" ? 0.18 * selected.rain_impact_score : 0.06 * selected.rain_impact_score;
    const predictedIndex = clamp(selected.congestion_index * factor + weatherPressure + allIncidents.length * 0.05);
    const probability = Math.min(0.98, Math.max(0.2, predictedIndex / 100 + selected.road_risk_score / 500));
    const riskScore = clamp(predictedIndex * 0.55 + selected.road_risk_score * 0.2 + selected.fatality_risk_score * 0.15 + weatherPressure);

    const districtRoads: Record<string, string[]> = {
      Chennai: ["GST Road", "OMR", "Anna Salai", "Inner Ring Road", "ECR"],
      Kancheepuram: ["NH48", "Sriperumbudur corridor", "Oragadam Road"],
      Coimbatore: ["Avinashi Road", "Mettupalayam Road", "Trichy Road"],
      Tiruchirappalli: ["Thanjavur Road", "Cantonment", "NH38"],
      Madurai: ["Periyar junction", "Madurai Bypass", "Alagar Kovil Road"],
      Salem: ["NH544", "Five Roads", "Omalur Road"],
      Tirunelveli: ["Palayamkottai Road", "NH44", "Vannarpettai"],
      Vellore: ["NH48 bypass", "Katpadi road", "Green Circle"],
      Thanjavur: ["Trichy road", "Karanthai bypass", "Marys corner"],
      Thoothukudi: ["Port road", "Palayamkottai highway", "VVD signal"],
    };
    const roads = districtRoads[selectedDistrict] || ["arterial corridors"];

    const prediction = {
      district: selectedDistrict,
      horizon,
      predicted_congestion_index: predictedIndex,
      probability: parseFloat(probability.toFixed(2)),
      risk_score: riskScore,
      likely_roads: roads.slice(0, 4),
      explanation: [
        `${selectedDistrict} base congestion is ${selected.congestion_index}/100.`,
        `${horizon} forecast applies live volume, incident load, signal efficiency, and scenario pressure.`,
        `Rain impact ${selected.rain_impact_score}/100 and road risk ${selected.road_risk_score}/100 influence confidence.`,
      ],
      recommended_actions: [
        `Prioritize adaptive signal timing on ${roads[0]}.`,
        `Publish congestion advisory for ${roads[1] || roads[0]}.`,
        "Keep one patrol and one tow resource staged near the highest-risk junction.",
      ],
      confidence: parseFloat(Math.min(0.94, 0.68 + riskScore / 400).toFixed(2)),
    };

    // 4. Hotspots
    const rainBonus = scenario === "heavy_rain" ? 0.07 : 0;
    const eventBonus = scenario === "festival_event" ? 0.04 : 0;
    const districtHotspots = HOTSPOTS.filter(h => h.district === selectedDistrict);
    const matchedHotspots = districtHotspots.length ? districtHotspots : HOTSPOTS.slice(0, 2);
    const hotspots = matchedHotspots.map(h => ({
      ...h,
      accident_probability: parseFloat(Math.min(0.96, h.accident_probability + rainBonus + eventBonus).toFixed(2)),
      fatality_risk_score: clamp(h.fatality_risk_score + rainBonus * 100 + eventBonus * 70),
    })).sort((a, b) => b.accident_probability - a.accident_probability);

    // 5. Smart signal plans
    const baseCycle = selectedDistrict === "Chennai" ? 120 : 105;
    const signalPlans = roads.slice(0, 3).map((road, index) => {
      const recommended = Math.round(baseCycle + congestionPressure * 0.45 - index * 6);
      return {
        corridor: road,
        district: selectedDistrict,
        current_cycle_sec: baseCycle - index * 5,
        recommended_cycle_sec: Math.max(75, recommended),
        green_wave_offset_sec: 18 + index * 9,
        expected_delay_reduction_pct: clamp(10 + congestionPressure * 0.42 - index * 2, 4, 32),
        explanation: `Shift green time toward ${road} while preserving pedestrian clearance and emergency preemption.`,
      };
    });

    // 6. Emergency Route
    const priorityIncident = allIncidents.find(i => i.severity === "critical" || i.severity === "high") || allIncidents[0] || INCIDENTS[0];
    const routeBank: Record<string, string[]> = {
      Chennai: ["Tambaram", "GST Road", "Kathipara", "Guindy", "Rajiv Gandhi Government Hospital"],
      Kancheepuram: ["Sriperumbudur", "NH48 service road", "Poonamallee", "Saveetha Medical College"],
      Coimbatore: ["Avinashi Road", "Lakshmi Mills", "GKNM Hospital"],
      Madurai: ["Periyar", "Goripalayam", "Government Rajaji Hospital"],
      Vellore: ["Green Circle", "Katpadi road", "CMC Hospital"],
      Thanjavur: ["Marys corner", "Trichy road", "Thanjavur Medical College Hospital"],
      Thoothukudi: ["VVD signal", "Port road", "Thoothukudi Government Medical College Hospital"],
    };
    const eRoute = routeBank[selectedDistrict] || [priorityIncident.road, "arterial bypass", "nearest trauma care center"];
    const delay = scenario === "heavy_rain" ? 3.5 : scenario === "evening_peak" ? 1.5 : 0;
    const eta = Math.max(6.0, selected.emergency_response_time_min - 5.2 + delay);
    const emergencyRoute = {
      request_id: `ER-${selectedDistrict.slice(0, 3).toUpperCase()}-2035`,
      incident_location: priorityIncident.road,
      hospital: eRoute[eRoute.length - 1],
      police_unit: `${selectedDistrict} Traffic Patrol Alpha`,
      recommended_route: eRoute,
      eta_min: parseFloat(eta.toFixed(1)),
      time_saved_min: parseFloat(Math.max(2.4, selected.emergency_response_time_min - eta).toFixed(1)),
      actions: [
        "Enable green-wave preemption on approach signals.",
        "Broadcast route clearance instructions to nearby patrol units.",
        "Pre-notify hospital emergency trauma desk.",
      ],
    };

    // 7. Weather impact
    const floodRisk = clamp(selected.rain_impact_score * (scenario === "heavy_rain" ? 1.18 : 0.62));
    const weatherRecommendation = floodRisk >= 55
      ? `Route heavy vehicles away from ${roads[0]} and pre-stage pumps near low-lying underpasses.`
      : `Monitor rain-sensitive points on ${roads[0]} and keep diversion templates ready.`;
    const weatherImpact = {
      district: selectedDistrict,
      rain_risk: selected.rain_impact_score,
      flood_risk: floodRisk,
      affected_routes: roads.slice(0, 3),
      recommendation: weatherRecommendation,
    };

    // 8. Aggregate analytics
    const topDistricts = [...districts].sort((a, b) => b.congestion_index - a.congestion_index);
    const totalIncidents = districts.reduce((acc, curr) => acc + curr.incident_count, 0) + citizenReports.length;
    const meanCongestion = clamp(districts.reduce((acc, curr) => acc + curr.congestion_index, 0) / districts.length);
    const meanRisk = clamp(districts.reduce((acc, curr) => acc + curr.road_risk_score, 0) / districts.length);
    const meanFatality = clamp(districts.reduce((acc, curr) => acc + curr.fatality_risk_score, 0) / districts.length);
    const meanResponseTime = parseFloat((districts.reduce((acc, curr) => acc + curr.emergency_response_time_min, 0) / districts.length).toFixed(1));
    const meanTravelTime = parseFloat((districts.reduce((acc, curr) => acc + curr.average_travel_time_min, 0) / districts.length).toFixed(1));

    const analytics = {
      statewide_congestion_index: meanCongestion,
      average_travel_time_min: meanTravelTime,
      road_risk_score: meanRisk,
      incident_count: totalIncidents,
      fatality_risk_score: meanFatality,
      emergency_response_time_min: meanResponseTime,
      top_districts_by_congestion: topDistricts.slice(0, 5),
      monthly_trend: MONTHLY_TREND,
      ai_recommendations: [
        `Deploy strategic patrol buffers near Five Roads in Salem to mitigate highway-city merge risk.`,
        `Adjust cycle thresholds in Coimbatore by +15s to counter evening transit congestion.`,
        `Maintain OMR express lane tidal staging during peak evening hours in Chennai.`,
        `Use weather-aware diversion messages when rain risk crosses 55/100.`,
      ],
    };

    // 9. Executive KPIs
    const executive_kpis = [
      {
        role: "minister" as const,
        headline: "Statewide mobility health",
        metrics: {
          congestion_index: meanCongestion,
          incident_count: totalIncidents,
          fatality_risk_score: meanFatality,
        },
        decisions_needed: ["Approve high-risk corridor intervention plan", "Fund AI signal expansion to 500 junctions"],
      },
      {
        role: "commissioner" as const,
        headline: "City control-room priorities",
        metrics: { response_time_min: meanResponseTime, road_risk: meanRisk },
        decisions_needed: ["Rebalance patrol roster", "Escalate top accident hotspots"],
      },
      {
        role: "district_collector" as const,
        headline: `${selectedDistrict} district action board`,
        metrics: {
          district: selectedDistrict,
          rank: topDistricts.findIndex(d => d.district === selectedDistrict) + 1 || "watch",
        },
        decisions_needed: ["Coordinate road works, police, health, and disaster response desks"],
      },
    ];

    // 10. Agent recommendations & runs
    const primaryHotspot = hotspots[0] || HOTSPOTS[0];
    const agentRecommendations = [
      {
        agent: "AI Congestion Prediction Agent",
        status: "active" as const,
        confidence: prediction.confidence,
        severity: prediction.risk_score >= 70 ? "high" as const : "moderate" as const,
        recommendation: `${prediction.horizon} congestion likely on ${prediction.likely_roads.slice(0, 2).join(", ")}. Risk score ${prediction.risk_score}/100.`,
        explainability: prediction.explanation,
        evidence: [{ claim: "Forecast blends live volume, incidents, weather, and signal efficiency.", source: "sim", detail: "", confidence: prediction.confidence }],
      },
      {
        agent: "AI Accident Triage Agent",
        status: "active" as const,
        confidence: parseFloat(Math.min(0.94, primaryHotspot.accident_probability + 0.12).toFixed(2)),
        severity: primaryHotspot.fatality_risk_score >= 70 ? "critical" as const : "high" as const,
        recommendation: `Accident hotspot detected at ${primaryHotspot.junction}; fatality risk ${primaryHotspot.fatality_risk_score}/100.`,
        explainability: primaryHotspot.drivers,
        evidence: [{ claim: "Hotspot ranking from historic collisions, speed variance, weather, and geometry.", source: "sim", detail: "", confidence: 0.88 }],
      },
      {
        agent: "AI Smart Signal Agent",
        status: "active" as const,
        confidence: 0.91,
        severity: "moderate" as const,
        recommendation: `Adaptive timing can reduce delay around ${prediction.likely_roads[0]} by 10-32%.`,
        explainability: ["Green-wave offsets prioritize arterial throughput.", "Emergency preemption remains enabled."],
        evidence: [{ claim: "Adaptive logic optimized over green-wave parameters.", source: "sim", detail: "", confidence: 0.91 }]
      },
      {
        agent: "AI Emergency Response Agent",
        status: "critical" as const,
        confidence: 0.93,
        severity: "critical" as const,
        recommendation: `Route ambulance via ${emergencyRoute.recommended_route.slice(0, 3).join(" -> ")}; ETA ${emergencyRoute.eta_min} min.`,
        explainability: emergencyRoute.actions,
        evidence: [{ claim: "Shortest-path dynamic routing matching live delay constraints.", source: "sim", detail: "", confidence: 0.93 }]
      },
      {
        agent: "AI Enforcement Agent",
        status: "active" as const,
        confidence: 0.88,
        severity: "moderate" as const,
        recommendation: `${selected.enforcement_detections} detections require targeted enforcement in ${selected.district}.`,
        explainability: ["Helmet, seatbelt, wrong-side driving, and red-light violations are prioritized by collision risk."],
        evidence: []
      },
      {
        agent: "AI Weather Impact Agent",
        status: "active" as const,
        confidence: 0.8,
        severity: weatherImpact.flood_risk >= 55 ? "high" as const : "moderate" as const,
        recommendation: weatherImpact.recommendation,
        explainability: [`Rain risk ${weatherImpact.rain_risk}/100.`, `Flood risk ${weatherImpact.flood_risk}/100.`],
        evidence: []
      },
      {
        agent: "Citizen Traffic Agent",
        status: "active" as const,
        confidence: 0.86,
        severity: "moderate" as const,
        recommendation: "Cluster citizen reports with police incidents to validate pothole, flooding, and congestion complaints.",
        explainability: ["Duplicate reports raise confidence.", "Reports near hotspots are escalated first."],
        evidence: []
      },
    ];

    const agentRuns = agentRecommendations.map(rec => ({
      agent_name: rec.agent,
      status: rec.severity === "critical" ? "escalated" as const : "active" as const,
      confidence: rec.confidence,
      output: { recommendation: rec.recommendation, severity: rec.severity },
      recommendations: [rec],
    }));

    return {
      generated_at: new Date().toISOString(),
      selected_district: selectedDistrict,
      horizon,
      scenario,
      districts,
      incidents: allIncidents,
      congestion_prediction: prediction,
      accident_hotspots: hotspots,
      signal_plans: signalPlans,
      emergency_route: emergencyRoute,
      enforcement_metrics: ENFORCEMENT_METRICS,
      weather_impact: weatherImpact,
      analytics,
      agent_runs: agentRuns,
      executive_kpis,
      citizen_acknowledgement: citizenReports.length > 0 ? "Citizen reports successfully fused into real-time operational state." : "",
    };
  }, [selectedDistrict, horizon, scenario, citizenReports]);

  // Compute stats for current view
  const currentSnapshot = state.districts.find(d => d.district === selectedDistrict) || state.districts[0];

  // Handle citizen report submit
  const handleCitizenSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const newReport: CitizenReport = {
      report_type: formType,
      district: formDistrict,
      road: formRoad,
      severity: formSeverity,
      description: formDesc,
      reporter_role: "citizen",
      created_at: new Date().toISOString(),
    };
    setCitizenReports(prev => [newReport, ...prev]);
    setFormAck(`Report accepted for ${formRoad}. The Citizen Traffic Agent fused it into incident triage, accident risk, and dispatch recommendations.`);
    setTimeout(() => setFormAck(""), 6000);
  };

  // Handle chatbot send
  const handleChatSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatMessage.trim()) return;
    
    const userMsg = chatMessage;
    setChatMessage("");
    setChatHistory(prev => [...prev, { role: "user", content: userMsg }]);
    setIsChatLoading(true);

    try {
      const reply = await queryTrafficAssistant(userMsg, state);
      setChatHistory(prev => [...prev, { role: "assistant", content: reply }]);
    } catch (err) {
      setChatHistory(prev => [...prev, { role: "assistant", content: "Error fetching answer. Please try again." }]);
    } finally {
      setIsChatLoading(false);
    }
  };

  // Helper color indicators
  const getSeverityBadgeColor = (sev: string) => {
    switch (sev) {
      case "critical": return "bg-red-500/20 text-red-400 border border-red-500/30";
      case "high": return "bg-orange-500/20 text-orange-400 border border-orange-500/30";
      case "moderate": return "bg-yellow-500/20 text-yellow-400 border border-yellow-500/30";
      default: return "bg-green-500/20 text-green-400 border border-green-500/30";
    }
  };

  const getScoreColorClass = (score: number) => {
    if (score >= 75) return "text-red-400";
    if (score >= 55) return "text-yellow-400";
    return "text-green-400";
  };

  // Coordinates mapping for map labels & clickable circles
  const mapNodes = [
    { name: "Chennai", cx: 640, cy: 98, r: 17, textX: 640, textY: 82 },
    { name: "Kancheepuram", cx: 580, cy: 145, r: 14, textX: 566, textY: 134 },
    { name: "Coimbatore", cx: 242, cy: 126, r: 13, textX: 210, textY: 156 },
    { name: "Tiruchirappalli", cx: 453, cy: 241, r: 14, textX: 428, textY: 222 },
    { name: "Madurai", cx: 340, cy: 304, r: 12, textX: 340, textY: 292 },
    { name: "Salem", cx: 356, cy: 152, r: 12, textX: 356, textY: 140 },
    { name: "Tirunelveli", cx: 362, cy: 384, r: 12, textX: 362, textY: 372 },
    { name: "Vellore", cx: 470, cy: 125, r: 12, textX: 470, textY: 110 },
    { name: "Thanjavur", cx: 510, cy: 235, r: 12, textX: 510, textY: 220 },
    { name: "Thoothukudi", cx: 430, cy: 375, r: 12, textX: 430, textY: 360 },
  ];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col md:flex-row antialiased">
      
      {/* Sidebar Nav */}
      <aside className="w-full md:w-64 bg-slate-900 border-r border-slate-800 flex flex-col shrink-0">
        <div className="p-5 border-b border-slate-800 flex items-center gap-3">
          {BASE64_LOGO ? (
            <img 
              src={`data:image/png;base64,${BASE64_LOGO}`} 
              className="w-10 h-10 rounded-lg object-cover border border-blue-500/30 animate-radar" 
              alt="TN Traffic AI Logo" 
            />
          ) : (
            <div className="w-10 h-10 rounded-lg bg-blue-600 flex items-center justify-center font-bold text-white shadow shadow-blue-500">
              TN
            </div>
          )}
          <div>
            <h1 className="font-extrabold text-lg text-slate-100 tracking-tight">TN Traffic AI</h1>
            <p className="text-xs text-slate-400">Mobility Mission 2035</p>
          </div>
        </div>

        <nav className="flex-1 p-4 space-y-1.5 overflow-y-auto">
          {[
            { id: "command", label: "Command Center", icon: Map },
            { id: "agents", label: "AI Agent Workflows", icon: Cpu },
            { id: "analytics", label: "Analytics Center", icon: BarChart3 },
            { id: "executive", label: "Executive Board", icon: UserCheck },
            { id: "citizen", label: "Citizen Traffic Agent", icon: PlusCircle },
            { id: "architecture", label: "Architecture Spec", icon: Database },
          ].map(tab => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setCurrentTab(tab.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold transition-all duration-200 ${
                  currentTab === tab.id 
                    ? "bg-blue-600 text-white shadow shadow-blue-500/20" 
                    : "text-slate-350 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Sidebar settings & floating chat toggle */}
        <div className="p-4 border-t border-slate-800 space-y-3 bg-slate-950/40">
          <button
            onClick={() => setIsChatOpen(prev => !prev)}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-sm font-semibold border border-slate-700 transition"
          >
            <Bot className="w-4 h-4 text-blue-400" />
            <span>AI Traffic Assistant</span>
          </button>

          {/* API settings accordion in sidebar */}
          <div className="border border-slate-800 rounded-lg overflow-hidden">
            <button
              onClick={() => setShowApiKeySettings(prev => !prev)}
              className="w-full px-3 py-2 flex items-center justify-between bg-slate-900/60 hover:bg-slate-900 text-xs font-semibold text-slate-400"
            >
              <div className="flex items-center gap-1.5">
                <Settings className="w-3.5 h-3.5" />
                <span>API Settings</span>
              </div>
              <ChevronRight className={`w-3.5 h-3.5 transition-transform duration-200 ${showApiKeySettings ? 'rotate-90' : ''}`} />
            </button>
            {showApiKeySettings && (
              <div className="p-2.5 bg-slate-950 space-y-2 border-t border-slate-800">
                <label className="block text-[10px] font-bold text-slate-400 uppercase tracking-wider">Gemini API Key</label>
                <input
                  type="password"
                  placeholder="Enter key (AIzaSy...)"
                  value={apiKey}
                  onChange={(e) => handleSaveApiKey(e.target.value)}
                  className="w-full px-2 py-1.5 bg-slate-900 border border-slate-850 rounded text-xs text-slate-200 focus:outline-none focus:border-blue-500"
                />
                <p className="text-[9px] text-slate-500 leading-tight">
                  Saves to localStorage. Overrides environment key.
                </p>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2.5 text-xs text-slate-500 px-1">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
            <span>All AI systems active</span>
          </div>
        </div>
      </aside>

      {/* Main Workspace Area */}
      <div className="flex-1 flex flex-col min-w-0 bg-slate-950">
        
        {/* Top Header */}
        <header className="px-6 py-4 bg-slate-900/80 border-b border-slate-800 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <p className="text-xs font-semibold text-blue-400 uppercase tracking-widest">Tamil Nadu Smart Mobility Mission 2035</p>
            <h2 className="text-xl font-bold text-white tracking-tight flex items-center gap-2 mt-0.5">
              <span>Traffic Command Control</span>
              <span className="text-xs bg-blue-500/20 text-blue-400 border border-blue-500/30 px-2 py-0.5 rounded font-mono">Live Simulation</span>
            </h2>
          </div>

          {/* Controls Bar */}
          <div className="flex flex-wrap items-center gap-3">
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">District</label>
              <select
                value={selectedDistrict}
                onChange={(e) => setSelectedDistrict(e.target.value)}
                className="bg-slate-800 border border-slate-700 rounded px-2.5 py-1 text-xs text-white focus:outline-none focus:border-blue-500"
              >
                {DISTRICT_SNAPSHOTS.map(d => (
                  <option key={d.district} value={d.district}>{d.district}</option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Horizon</label>
              <select
                value={horizon}
                onChange={(e) => setHorizon(e.target.value as ForecastHorizon)}
                className="bg-slate-800 border border-slate-700 rounded px-2.5 py-1 text-xs text-white focus:outline-none focus:border-blue-500"
              >
                <option value="15 mins">15 mins</option>
                <option value="30 mins">30 mins</option>
                <option value="1 hour">1 hour</option>
                <option value="24 hours">24 hours</option>
              </select>
            </div>

            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Scenario</label>
              <select
                value={scenario}
                onChange={(e) => setScenario(e.target.value as any)}
                className="bg-slate-800 border border-slate-700 rounded px-2.5 py-1 text-xs text-white focus:outline-none focus:border-blue-500"
              >
                <option value="normal">Normal Flow</option>
                <option value="evening_peak">Evening Peak</option>
                <option value="heavy_rain">Heavy Monsoon Rain</option>
                <option value="festival_event">Festival Event Traffic</option>
              </select>
            </div>

            <div className="self-end">
              <span className="hidden sm:inline-block font-mono text-xs text-slate-400 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded">
                {currentTime.toLocaleTimeString()}
              </span>
            </div>
          </div>
        </header>

        {/* Tab Canvas Workspace */}
        <main className="flex-1 p-6 overflow-y-auto">
          
          {/* TAB 1: Command Center */}
          {currentTab === "command" && (
            <div className="space-y-6">
              
              {/* KPIs Grid */}
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                {[
                  { label: "Congestion Index", val: `${state.analytics.statewide_congestion_index}/100`, sub: `${selectedDistrict}: ${currentSnapshot.congestion_index}`, color: getScoreColorClass(state.analytics.statewide_congestion_index) },
                  { label: "Avg Travel Time", val: `${state.analytics.average_travel_time_min} min`, sub: `${selectedDistrict}: ${currentSnapshot.average_travel_time_min}m`, color: "text-white" },
                  { label: "Road Risk Score", val: `${state.analytics.road_risk_score}/100`, sub: "Accident weighted", color: getScoreColorClass(state.analytics.road_risk_score) },
                  { label: "Incident Count", val: `${state.analytics.incident_count}`, sub: "Active statewide", color: "text-red-400" },
                  { label: "Fatality Risk Score", val: `${state.analytics.fatality_risk_score}/100`, sub: "Normalized", color: getScoreColorClass(state.analytics.fatality_risk_score) },
                  { label: "Emergency response", val: `${state.analytics.emergency_response_time_min} min`, sub: `ETA: ${state.emergency_route.eta_min}m`, color: "text-blue-400" },
                ].map((kpi, idx) => (
                  <div key={idx} className="glass-panel p-4 rounded-xl flex flex-col justify-between min-h-[105px]">
                    <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">{kpi.label}</span>
                    <strong className={`text-2xl font-extrabold tracking-tight mt-1 ${kpi.color}`}>{kpi.val}</strong>
                    <span className="text-xs text-slate-500 truncate mt-1">{kpi.sub}</span>
                  </div>
                ))}
              </div>

              {/* Main Panel Grid: Map + Agent Quickbar */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                {/* SVG Traffic Map (2 cols) */}
                <div className="lg:col-span-2 glass-panel rounded-xl overflow-hidden flex flex-col">
                  <div className="px-5 py-4 border-b border-slate-800/80 bg-slate-900/30 flex items-center justify-between">
                    <div>
                      <h3 className="font-bold text-sm text-slate-200">Interactive Map Layer</h3>
                      <p className="text-xs text-slate-500">Selected: {selectedDistrict} | Click node to inspect</p>
                    </div>
                    <div className="flex gap-2">
                      <span className="flex items-center gap-1 text-[10px] font-semibold text-slate-400 bg-slate-900 px-2 py-1 rounded border border-slate-800">
                        <span className="w-1.5 h-1.5 rounded-full bg-green-500"></span> Low flow
                      </span>
                      <span className="flex items-center gap-1 text-[10px] font-semibold text-slate-400 bg-slate-900 px-2 py-1 rounded border border-slate-800">
                        <span className="w-1.5 h-1.5 rounded-full bg-yellow-500"></span> Mod
                      </span>
                      <span className="flex items-center gap-1 text-[10px] font-semibold text-slate-400 bg-slate-900 px-2 py-1 rounded border border-slate-800">
                        <span className="w-1.5 h-1.5 rounded-full bg-red-500"></span> Severe
                      </span>
                    </div>
                  </div>

                  <div className="p-4 bg-slate-950 flex-1 flex items-center justify-center relative min-h-[360px] max-h-[460px]">
                    <svg viewBox="0 0 920 430" className="w-full h-full object-contain" role="img" aria-label="Tamil Nadu Traffic Map">
                      <defs>
                        <linearGradient id="sea" x1="0" x2="1">
                          <stop offset="0" stopColor="#0f172a" />
                          <stop offset="1" stopColor="#1e293b" />
                        </linearGradient>
                      </defs>
                      
                      {/* Ocean Background */}
                      <rect width="920" height="430" fill="#0b0f19" />
                      <path d="M665 0 L920 0 L920 430 L710 430 C705 365 735 316 712 260 C691 209 723 166 690 122 C669 94 677 52 665 0Z" fill="url(#sea)" />
                      
                      {/* Land Boundary */}
                      <path d="M284 34 C390 10 508 30 615 92 C682 131 715 219 684 298 C653 377 566 416 451 405 C325 392 209 348 155 255 C102 165 167 61 284 34Z" fill="#111827" stroke="#1f2937" strokeWidth="2" />
                      
                      {/* Roads / Arteries */}
                      <path d="M170 270 C260 230 359 218 455 195 C556 170 610 130 684 92" fill="none" stroke="#22c55e" strokeWidth="5" strokeLinecap="round" opacity=".6" />
                      <path d="M190 250 C301 246 392 260 503 254 C594 249 642 232 700 210" fill="none" stroke="#eab308" strokeWidth="4" strokeLinecap="round" />
                      <path d="M260 86 C311 146 342 199 378 260 C417 327 478 363 552 396" fill="none" stroke="#22c55e" strokeWidth="4" strokeLinecap="round" />
                      <path d="M610 88 C590 151 582 203 594 263 C605 319 633 359 673 393" fill="none" stroke="#ef4444" strokeWidth="5" strokeLinecap="round" />
                      <path d="M242 126 C318 158 387 176 476 188 C554 199 617 208 700 240" fill="none" stroke="#ef4444" strokeWidth="3" strokeLinecap="round" opacity=".8" />
                      
                      {/* Emergency Route Overlay */}
                      <path d="M310 390 C352 328 407 285 455 241 C502 198 552 147 604 70" fill="none" stroke="#3b82f6" strokeWidth="3" strokeLinecap="round" strokeDasharray="6 6" className="animate-flow-fast" />

                      {/* Map Nodes (Clickable Districts) */}
                      {mapNodes.map((n) => {
                        const dist = state.districts.find(d => d.district === n.name) || currentSnapshot;
                        const isSel = n.name === selectedDistrict;
                        const color = dist.congestion_index >= 70 ? "#ef4444" : dist.congestion_index >= 55 ? "#eab308" : "#22c55e";
                        
                        return (
                          <g 
                            key={n.name} 
                            onClick={() => setSelectedDistrict(n.name)}
                            className="group cursor-pointer"
                          >
                            {/* Selected Pulsing Glow Ring */}
                            {isSel && (
                              <circle 
                                cx={n.cx} 
                                cy={n.cy} 
                                r={n.r + 6} 
                                fill="transparent" 
                                stroke="#3b82f6" 
                                strokeWidth="2.5"
                                strokeDasharray="3 3"
                                className="origin-center animate-spin"
                              />
                            )}
                            
                            {/* Outer boundary circle */}
                            <circle 
                              cx={n.cx} 
                              cy={n.cy} 
                              r={isSel ? n.r + 2 : n.r} 
                              fill="#1e293b" 
                              stroke={color} 
                              strokeWidth={isSel ? 4.5 : 3} 
                              className="map-node transition-all group-hover:scale-110"
                            />
                            
                            {/* Inner dot */}
                            <circle cx={n.cx} cy={n.cy} r="4" fill="#fff" />
                            
                            {/* Label */}
                            <text 
                              x={n.cx} 
                              y={n.cy - n.r - 5} 
                              textAnchor="middle" 
                              fontSize="11" 
                              fontWeight={isSel ? "bold" : "normal"}
                              fill={isSel ? "#60a5fa" : "#94a3b8"}
                              className="pointer-events-none select-none font-sans drop-shadow-md"
                            >
                              {n.name}
                            </text>
                          </g>
                        );
                      })}
                    </svg>

                    {/* Integrated Legend overlay */}
                    <div className="absolute bottom-4 left-4 p-3 bg-slate-900/90 border border-slate-800 rounded-lg text-xs space-y-1">
                      <strong className="block text-[10px] text-slate-400 uppercase tracking-wider">Real-time Legend</strong>
                      <div className="flex items-center gap-2"><span className="w-3 h-1.5 rounded-full bg-green-500"></span> <span className="text-slate-350">Optimal (0-54)</span></div>
                      <div className="flex items-center gap-2"><span className="w-3 h-1.5 rounded-full bg-yellow-500"></span> <span className="text-slate-350">Heavy (55-69)</span></div>
                      <div className="flex items-center gap-2"><span className="w-3 h-1.5 rounded-full bg-red-500"></span> <span className="text-slate-350">Gridlock (70-100)</span></div>
                      <div className="flex items-center gap-2"><span className="w-5 h-0.5 border-t border-dashed border-blue-500"></span> <span className="text-slate-350">Ambulance Lane</span></div>
                    </div>
                  </div>
                </div>

                {/* AI Agents Quick Panel */}
                <div className="glass-panel rounded-xl p-5 space-y-4">
                  <div>
                    <h3 className="font-bold text-sm text-slate-200">AI Agent Orchestration</h3>
                    <p className="text-xs text-slate-500">Multi-Agent dispatch recommendations</p>
                  </div>
                  
                  <div className="text-xs bg-blue-500/10 border border-blue-500/20 text-blue-300 p-3 rounded-lg leading-relaxed flex gap-2">
                    <ShieldAlert className="w-4 h-4 shrink-0 text-blue-400" />
                    <span>Gemini reasoning layer loaded. Fallback is operational when local key is not configured.</span>
                  </div>

                  <div className="space-y-3.5 max-h-[300px] overflow-y-auto pr-1">
                    {state.agent_runs.map((run, idx) => {
                      const rec = run.recommendations[0];
                      const statusColor = run.status === "escalated" ? "text-red-400" : "text-green-400";
                      
                      return (
                        <div key={idx} className="flex gap-3 border-b border-slate-800/80 pb-3 last:border-b-0 last:pb-0">
                          <div className="w-8 h-8 rounded bg-slate-800 border border-slate-700 flex items-center justify-center font-bold text-blue-400 text-xs shrink-0 mt-0.5">
                            {idx + 1}
                          </div>
                          <div className="space-y-1">
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-bold text-xs text-slate-200">{run.agent_name}</span>
                              <span className="text-[10px] font-semibold text-slate-500">Conf: {Math.round(run.confidence * 100)}%</span>
                            </div>
                            <p className="text-slate-400 text-xs leading-relaxed">{rec.recommendation}</p>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>

              {/* Bottom Row Grid */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                
                {/* Emergency Response */}
                <div className="glass-panel p-5 rounded-xl space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold text-sm text-slate-200">Emergency Routing</h3>
                    <span className="text-[10px] px-2 py-0.5 bg-blue-500/10 text-blue-400 border border-blue-500/20 rounded font-mono">
                      {state.emergency_route.request_id}
                    </span>
                  </div>
                  
                  <div className="space-y-2 text-xs">
                    <div className="flex justify-between border-b border-slate-850 py-1.5 text-slate-350">
                      <span>Hospital Trauma Care</span>
                      <strong className="text-slate-200">{state.emergency_route.hospital}</strong>
                    </div>
                    <div className="flex justify-between border-b border-slate-850 py-1.5 text-slate-350">
                      <span>Assigned Escort</span>
                      <strong className="text-slate-200">{state.emergency_route.police_unit}</strong>
                    </div>
                    <div className="flex justify-between border-b border-slate-850 py-1.5 text-slate-350">
                      <span>Active Route Path</span>
                      <span className="text-slate-200 font-semibold">{state.emergency_route.recommended_route.join(" → ")}</span>
                    </div>
                    <div className="flex justify-between border-b border-slate-850 py-1.5 text-slate-350">
                      <span>Estimated Duration</span>
                      <strong className="text-blue-400 text-sm">{state.emergency_route.eta_min} mins</strong>
                    </div>
                    <div className="flex justify-between border-b border-slate-850 py-1.5 text-slate-350">
                      <span>Emergency Delay Delta</span>
                      <strong className="text-green-400">{state.emergency_route.time_saved_min} mins saved</strong>
                    </div>
                  </div>
                </div>

                {/* Smart Signal Control */}
                <div className="glass-panel p-5 rounded-xl space-y-4">
                  <h3 className="font-bold text-sm text-slate-200">Adaptive Signal Timing</h3>
                  <div className="space-y-3.5">
                    {state.signal_plans.map((plan, idx) => (
                      <div key={idx} className="text-xs border-b border-slate-850 pb-2.5 last:border-0 last:pb-0">
                        <div className="flex justify-between font-bold text-slate-200">
                          <span>{plan.corridor}</span>
                          <span className="text-green-400">-{plan.expected_delay_reduction_pct}% Delay</span>
                        </div>
                        <div className="flex justify-between text-slate-400 text-[10px] mt-1">
                          <span>Cycle: {plan.current_cycle_sec}s → {plan.recommended_cycle_sec}s</span>
                          <span>Offset: +{plan.green_wave_offset_sec}s</span>
                        </div>
                        <p className="text-slate-500 text-[10px] mt-1 leading-tight">{plan.explanation}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Weather & Enforcement */}
                <div className="glass-panel p-5 rounded-xl space-y-4">
                  <h3 className="font-bold text-sm text-slate-200">Weather & Enforcement</h3>
                  
                  {/* Weather panel */}
                  <div className="bg-slate-900/60 p-3 rounded-lg border border-slate-800 space-y-2">
                    <div className="flex justify-between text-xs font-bold text-slate-200">
                      <span className="flex items-center gap-1"><CloudRain className="w-3.5 h-3.5 text-blue-400" /> Weather Risk</span>
                      <span>Rain: {state.weather_impact.rain_risk}/100</span>
                    </div>
                    <p className="text-[10px] text-slate-400 leading-relaxed">{state.weather_impact.recommendation}</p>
                  </div>

                  {/* Enforcement panel */}
                  <div className="space-y-2 text-xs">
                    {state.enforcement_metrics.map((m, idx) => (
                      <div key={idx} className="flex items-center justify-between border-b border-slate-850 pb-1.5 last:border-0 last:pb-0">
                        <span className="text-slate-350">{m.label}</span>
                        <div className="flex items-center gap-2">
                          <strong className="text-slate-200">{m.detections}</strong>
                          <span className={`text-[10px] ${m.change_pct > 0 ? 'text-red-400' : 'text-green-400'}`}>
                            {m.change_pct > 0 ? `+${m.change_pct}%` : `${m.change_pct}%`}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

              </div>

            </div>
          )}

          {/* TAB 2: AI Agents Workflows */}
          {currentTab === "agents" && (
            <div className="space-y-6">
              <div className="glass-panel p-5 rounded-xl border border-slate-800 bg-slate-900/20">
                <h3 className="text-lg font-bold text-slate-100">Multi-Agent Reasoning Grid</h3>
                <p className="text-xs text-slate-400 mt-1">Autonomous reasoning verification, confidence levels, and active context logs.</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {state.agent_runs.map((run, idx) => {
                  const rec = run.recommendations[0];
                  const severityBadge = getSeverityBadgeColor(rec.severity);
                  
                  return (
                    <div key={idx} className="glass-panel p-5 rounded-xl flex flex-col justify-between space-y-4">
                      <div className="space-y-3">
                        <div className="flex items-start justify-between">
                          <div>
                            <h4 className="font-bold text-sm text-slate-200">{run.agent_name}</h4>
                            <span className="text-[10px] text-slate-500 uppercase tracking-widest font-mono">ID: AG-{(idx+1)*12}</span>
                          </div>
                          <span className={`text-[10px] px-2 py-0.5 rounded font-bold uppercase ${severityBadge}`}>
                            {rec.severity}
                          </span>
                        </div>

                        <div className="space-y-1.5">
                          <div className="flex justify-between text-[11px] text-slate-400">
                            <span>Reasoning Confidence</span>
                            <strong>{Math.round(run.confidence * 100)}%</strong>
                          </div>
                          <div className="w-full bg-slate-850 h-1.5 rounded-full overflow-hidden">
                            <div className="bg-blue-500 h-full rounded-full" style={{ width: `${run.confidence * 100}%` }}></div>
                          </div>
                        </div>

                        <div className="p-3 bg-slate-950/60 rounded border border-slate-850 text-xs text-slate-350 leading-relaxed">
                          <strong>Active Recommendation:</strong>
                          <p className="mt-1 text-slate-200">{rec.recommendation}</p>
                        </div>
                      </div>

                      <div className="space-y-2 border-t border-slate-850 pt-3">
                        <span className="block text-[10px] font-bold text-slate-400 uppercase tracking-wider">Explainability Factors</span>
                        <ul className="text-xs space-y-1 text-slate-400 list-disc list-inside">
                          {rec.explainability.map((exp, eIdx) => (
                            <li key={eIdx} className="leading-tight">{exp}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* TAB 3: Analytics Center */}
          {currentTab === "analytics" && (
            <div className="space-y-6">
              
              {/* Top row: 3 SVG charts */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                {/* 1. Congestion index timeline chart */}
                <div className="glass-panel p-5 rounded-xl space-y-4">
                  <div>
                    <h3 className="font-bold text-sm text-slate-200">Statewide Hourly Congestion</h3>
                    <p className="text-xs text-slate-500">Timeline index with peak highlights</p>
                  </div>
                  
                  <div className="h-44 w-full flex items-center justify-center bg-slate-950/50 rounded-lg p-2">
                    <svg viewBox="0 0 440 200" className="w-full h-full overflow-visible">
                      <defs>
                        <linearGradient id="chartAreaGradient" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.25" />
                          <stop offset="100%" stopColor="#3b82f6" stopOpacity="0.0" />
                        </linearGradient>
                      </defs>
                      {/* Grid lines */}
                      {[0, 25, 50, 75, 100].map(val => {
                        const y = 160 - (val / 100) * 135;
                        return (
                          <g key={val}>
                            <line x1="45" y1={y} x2="405" y2={y} stroke="#1e293b" strokeWidth="1" strokeDasharray="3 3" />
                            <text x="35" y={y + 4} className="fill-slate-500 text-[10px]" textAnchor="end">{val}%</text>
                          </g>
                        );
                      })}
                      
                      {/* Line chart path data */}
                      {(() => {
                        const C = state.analytics.statewide_congestion_index;
                        const hourlyData = [
                          { hour: 0, val: C * 0.4 },
                          { hour: 3, val: C * 0.25 },
                          { hour: 6, val: C * 0.55 },
                          { hour: 9, val: Math.min(95, C * 1.15), isPeak: "Morning Peak" },
                          { hour: 12, val: C * 0.75 },
                          { hour: 15, val: C * 0.85 },
                          { hour: 18, val: Math.min(98, C * 1.25), isPeak: "Evening Peak" },
                          { hour: 21, val: C * 0.7 },
                          { hour: 24, val: C * 0.4 },
                        ];
                        const points = hourlyData.map((d, idx) => ({
                          x: 45 + idx * 45,
                          y: 160 - (d.val / 100) * 135,
                          ...d
                        }));
                        const linePath = `M ${points.map(p => `${p.x},${p.y}`).join(" L ")}`;
                        const areaPath = `M 45,160 L ${points.map(p => `${p.x},${p.y}`).join(" L ")} L 405,160 Z`;
                        
                        return (
                          <>
                            <path d={areaPath} fill="url(#chartAreaGradient)" />
                            <path d={linePath} fill="none" stroke="#3b82f6" strokeWidth="3" strokeLinecap="round" />
                            {points.map((p, idx) => (
                              <g key={idx}>
                                {p.isPeak ? (
                                  <>
                                    <line x1={p.x} y1={p.y} x2={p.x} y2="160" stroke="#ef4444" strokeDasharray="3 3" strokeWidth="1" />
                                    <circle cx={p.x} cy={p.y} r="5" fill="#1e293b" stroke="#ef4444" strokeWidth="2" />
                                    <text x={p.x} y={p.y - 12} className="fill-red-400 font-bold text-[9px]" textAnchor="middle">{p.isPeak}: {Math.round(p.val)}%</text>
                                  </>
                                ) : (
                                  <circle cx={p.x} cy={p.y} r="3.5" fill="#1e293b" stroke="#3b82f6" strokeWidth="2" />
                                )}
                              </g>
                            ))}
                            {/* X Axis labels */}
                            <text x="45" y="178" className="fill-slate-500 text-[9px]" textAnchor="middle">12 AM</text>
                            <text x="135" y="178" className="fill-slate-500 text-[9px]" textAnchor="middle">6 AM</text>
                            <text x="225" y="178" className="fill-slate-500 text-[9px]" textAnchor="middle">12 PM</text>
                            <text x="315" y="178" className="fill-slate-500 text-[9px]" textAnchor="middle">6 PM</text>
                            <text x="405" y="178" className="fill-slate-500 text-[9px]" textAnchor="middle">12 AM</text>
                          </>
                        );
                      })()}
                    </svg>
                  </div>
                </div>

                {/* 2. Incident Category Donut Chart */}
                <div className="glass-panel p-5 rounded-xl space-y-4">
                  <div>
                    <h3 className="font-bold text-sm text-slate-200">Incident Categories</h3>
                    <p className="text-xs text-slate-500">Statewide distribution percentage</p>
                  </div>
                  
                  <div className="h-44 w-full flex items-center justify-center bg-slate-950/50 rounded-lg p-2">
                    {(() => {
                      const counts = { accident: 0, flooding: 0, broken_signal: 0, congestion: 0, other: 0 };
                      state.incidents.forEach(inc => {
                        if (inc.incident_type in counts) {
                          counts[inc.incident_type as keyof typeof counts]++;
                        } else {
                          counts.other++;
                        }
                      });
                      
                      const total = Object.values(counts).reduce((acc, curr) => acc + curr, 0) || 5;
                      const categories = [
                        { key: "accident", label: "Accident", color: "#ef4444", count: counts.accident || 2 },
                        { key: "flooding", label: "Flooding", color: "#3b82f6", count: counts.flooding || 1 },
                        { key: "broken_signal", label: "Signal Fail", color: "#eab308", count: counts.broken_signal || 1 },
                        { key: "congestion", label: "Congestion", color: "#22c55e", count: counts.congestion || 1 },
                        { key: "other", label: "Other", color: "#64748b", count: counts.other || 1 },
                      ];

                      const circ = 345.575;
                      let accumulatedPercent = 0;
                      
                      return (
                        <div className="flex w-full items-center justify-around">
                          {/* Donut graphic */}
                          <div className="relative w-28 h-28 shrink-0">
                            <svg className="w-full h-full" viewBox="0 0 140 140">
                              {categories.map((cat, idx) => {
                                const pct = (cat.count / total) * 100;
                                if (pct <= 0) return null;
                                const strokeLength = (pct / 100) * circ;
                                const strokeOffset = circ - ((accumulatedPercent / 100) * circ);
                                accumulatedPercent += pct;
                                return (
                                  <circle
                                    key={idx}
                                    cx="70"
                                    cy="70"
                                    r="55"
                                    stroke={cat.color}
                                    strokeWidth="11"
                                    fill="transparent"
                                    strokeDasharray={`${strokeLength} ${circ}`}
                                    strokeDashoffset={strokeOffset}
                                    transform="rotate(-90 70 70)"
                                    className="donut-segment"
                                  />
                                );
                              })}
                              <circle cx="70" cy="70" r="46" fill="#020617" />
                            </svg>
                            <div className="absolute inset-0 flex flex-col items-center justify-center">
                              <strong className="text-lg font-extrabold text-slate-100">{total}</strong>
                              <span className="text-[8px] font-bold text-slate-500 uppercase tracking-widest">Active</span>
                            </div>
                          </div>

                          {/* Legend list */}
                          <div className="text-[10px] space-y-1.5 max-w-[120px]">
                            {categories.map((cat, idx) => (
                              <div key={idx} className="flex items-center gap-1.5">
                                <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: cat.color }}></span>
                                <span className="text-slate-300 truncate w-14">{cat.label}</span>
                                <strong className="text-slate-400 text-[9px]">({cat.count})</strong>
                              </div>
                            ))}
                          </div>
                        </div>
                      );
                    })()}
                  </div>
                </div>

                {/* 3. District Risk Scores horizontal bar chart */}
                <div className="glass-panel p-5 rounded-xl space-y-4">
                  <div>
                    <h3 className="font-bold text-sm text-slate-200">District Risk Levels</h3>
                    <p className="text-xs text-slate-500">Top 5 districts by safety risk index</p>
                  </div>
                  
                  <div className="h-44 w-full flex flex-col justify-center bg-slate-950/50 rounded-lg p-3 space-y-2.5">
                    {[...state.districts]
                      .sort((a, b) => b.road_risk_score - a.road_risk_score)
                      .slice(0, 5)
                      .map((d, idx) => {
                        const scoreColor = d.road_risk_score >= 70 ? "bg-red-500" : d.road_risk_score >= 55 ? "bg-yellow-500" : "bg-green-500";
                        return (
                          <div key={idx} className="space-y-1">
                            <div className="flex justify-between text-[10px] text-slate-350 font-semibold">
                              <span>{d.district}</span>
                              <strong className="text-slate-100">{d.road_risk_score}</strong>
                            </div>
                            <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden border border-slate-800">
                              <div 
                                className={`h-full rounded-full transition-all duration-500 ${scoreColor}`} 
                                style={{ width: `${d.road_risk_score}%` }}
                              ></div>
                            </div>
                          </div>
                        );
                      })}
                  </div>
                </div>

              </div>

              {/* AI recommendations card */}
              <div className="glass-panel p-5 rounded-xl space-y-3">
                <h3 className="font-bold text-sm text-slate-200">Statewide AI Optimization Recommendations</h3>
                <ul className="text-xs space-y-2 text-slate-400 list-disc list-inside">
                  {state.analytics.ai_recommendations.map((rec, idx) => (
                    <li key={idx} className="leading-relaxed"><span className="text-slate-300 font-medium">{rec}</span></li>
                  ))}
                </ul>
              </div>

            </div>
          )}

          {/* TAB 4: Executive Dashboard */}
          {currentTab === "executive" && (
            <div className="space-y-6">
              
              {/* Role selectors */}
              <div className="flex gap-2 border-b border-slate-800 pb-4">
                {[
                  { role: "minister", label: "Minister of Transport" },
                  { role: "commissioner", label: "Traffic Commissioner" },
                  { role: "district_collector", label: "District Collector" },
                ].map(item => (
                  <button
                    key={item.role}
                    onClick={() => setExecutiveRole(item.role as any)}
                    className={`px-4 py-2 rounded-lg text-xs font-bold border transition ${
                      executiveRole === item.role
                        ? "bg-blue-600/10 border-blue-500/55 text-blue-400"
                        : "border-slate-800 hover:border-slate-700 text-slate-400"
                    }`}
                  >
                    {item.label}
                  </button>
                ))}
              </div>

              {/* Render dynamic dashboard card based on role */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {(() => {
                  const activeKPI = state.executive_kpis.find(kpi => kpi.role === executiveRole);
                  if (!activeKPI) return null;
                  
                  return (
                    <>
                      {/* Left: Headline & Metrics */}
                      <div className="lg:col-span-2 glass-panel p-5 rounded-xl space-y-5">
                        <div className="border-b border-slate-850 pb-3 flex justify-between items-start">
                          <div>
                            <span className="text-[10px] font-bold text-blue-400 uppercase tracking-widest">Executive Briefing</span>
                            <h3 className="text-lg font-bold text-slate-100 mt-1">{activeKPI.headline}</h3>
                          </div>
                          <span className="text-xs bg-slate-900 border border-slate-800 px-3 py-1 rounded text-slate-300 capitalize">
                            Role: {activeKPI.role.replace("_", " ")}
                          </span>
                        </div>

                        {/* Role specific metrics display */}
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                          {Object.entries(activeKPI.metrics).map(([key, val]) => (
                            <div key={key} className="bg-slate-950/40 p-4 rounded-lg border border-slate-900">
                              <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider truncate block">
                                {key.replace(/_/g, " ")}
                              </span>
                              <strong className="text-2xl font-black text-slate-200 mt-2 block">
                                {typeof val === 'number' ? val.toLocaleString() : String(val)}
                              </strong>
                            </div>
                          ))}
                        </div>

                        {/* Interactive briefings */}
                        <div className="p-4 bg-slate-950/60 rounded-lg border border-slate-850 space-y-2">
                          <strong className="text-xs text-slate-300">Policy Guardrails & Directives</strong>
                          <p className="text-xs text-slate-400 leading-relaxed">
                            Under the TN Smart Mobility Mission guidelines, all decisions submitted below are pre-validated by the Agent reasoning policy engines before routing to active control systems.
                          </p>
                        </div>
                      </div>

                      {/* Right: Decisions Needed */}
                      <div className="glass-panel p-5 rounded-xl space-y-4">
                        <h3 className="font-bold text-sm text-slate-200">Decisions Awaiting Signature</h3>
                        
                        <div className="space-y-3.5">
                          {activeKPI.decisions_needed.map((dec, idx) => (
                            <div key={idx} className="flex gap-3 text-xs text-slate-350 items-start">
                              <input 
                                type="checkbox" 
                                id={`dec-${idx}`}
                                className="mt-0.5 w-4 h-4 rounded bg-slate-900 border-slate-800 text-blue-600 focus:ring-0 focus:ring-offset-0" 
                              />
                              <label htmlFor={`dec-${idx}`} className="leading-tight select-none cursor-pointer">
                                {dec}
                              </label>
                            </div>
                          ))}
                        </div>

                        <button 
                          onClick={() => alert("Decisions submitted successfully to agency desks.")}
                          className="w-full mt-4 py-2.5 bg-blue-600 hover:bg-blue-500 font-bold text-xs rounded-lg shadow-md transition"
                        >
                          Execute Approved Policy
                        </button>
                      </div>
                    </>
                  );
                })()}
              </div>

            </div>
          )}

          {/* TAB 5: Citizen Traffic Agent */}
          {currentTab === "citizen" && (
            <div className="space-y-6 max-w-2xl mx-auto">
              
              <div className="glass-panel p-5 rounded-xl border border-slate-800 bg-slate-900/20">
                <h3 className="text-lg font-bold text-slate-100 flex items-center gap-2">
                  <PlusCircle className="w-5 h-5 text-blue-400" />
                  <span>Citizen Incident Reporting Portal</span>
                </h3>
                <p className="text-xs text-slate-400 mt-1">Submit real-time reports to instantly influence safety scoring, ambulance staging, and smart timing calculations.</p>
              </div>

              {formAck && (
                <div className="bg-green-500/10 border border-green-500/30 text-green-400 p-4 rounded-xl text-xs leading-relaxed animate-pulse">
                  {formAck}
                </div>
              )}

              <form onSubmit={handleCitizenSubmit} className="glass-panel p-6 rounded-xl space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-xs font-bold text-slate-400 uppercase mb-1.5">Issue Type</label>
                    <select
                      value={formType}
                      onChange={(e) => setFormType(e.target.value as any)}
                      className="w-full bg-slate-900 border border-slate-850 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                    >
                      <option value="accident">Accident</option>
                      <option value="pothole">Pothole</option>
                      <option value="flooding">Flooding</option>
                      <option value="broken_signal">Broken Signal</option>
                      <option value="congestion">Traffic Congestion</option>
                      <option value="wrong_side_driving">Wrong-side Driving</option>
                      <option value="red_light_jump">Red-light Jumping</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-bold text-slate-400 uppercase mb-1.5">District</label>
                    <select
                      value={formDistrict}
                      onChange={(e) => setFormDistrict(e.target.value)}
                      className="w-full bg-slate-900 border border-slate-850 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                    >
                      {DISTRICT_SNAPSHOTS.map(d => (
                        <option key={d.district} value={d.district}>{d.district}</option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-bold text-slate-400 uppercase mb-1.5">Severity</label>
                    <select
                      value={formSeverity}
                      onChange={(e) => setFormSeverity(e.target.value as any)}
                      className="w-full bg-slate-900 border border-slate-850 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                    >
                      <option value="low">Low Impact</option>
                      <option value="moderate">Moderate</option>
                      <option value="high">High</option>
                      <option value="critical">Critical (Immediate dispatch)</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-400 uppercase mb-1.5">Road / Junction Location</label>
                  <input
                    type="text"
                    required
                    value={formRoad}
                    onChange={(e) => setFormRoad(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-850 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                    placeholder="E.g. GST Road near Tambaram"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-400 uppercase mb-1.5">Additional Description</label>
                  <textarea
                    rows={3}
                    value={formDesc}
                    onChange={(e) => setFormDesc(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-850 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
                    placeholder="Describe details (e.g. lane blockage, collision type, flooding depth)..."
                  />
                </div>

                <button
                  type="submit"
                  className="w-full py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg transition shadow-md shadow-blue-500/10"
                >
                  Submit Citizen Report
                </button>
              </form>
            </div>
          )}

          {/* TAB 6: Architecture Specifications */}
          {currentTab === "architecture" && (
            <div className="space-y-6">
              
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                {/* System Architecture */}
                <div className="glass-panel p-5 rounded-xl space-y-3">
                  <h3 className="font-bold text-sm text-slate-200">Backend Architecture Spec</h3>
                  <pre className="text-[10px] text-slate-400 font-mono bg-slate-950 p-4 rounded-lg overflow-x-auto leading-relaxed border border-slate-850">
{`Traffic cameras, loop sensors, GPS fleets, citizen reports, weather
        |
Ingestion Gateway -> Pub/Sub -> Validation and enrichment
        |
Firestore + Cloud SQL/PostGIS + BigQuery + Cloud Storage
        |
Gemini reasoning + prediction services + policy guardrails
        |
REST APIs, live stream, command center, mobile app`}
                  </pre>
                </div>

                {/* API Endpoints */}
                <div className="glass-panel p-5 rounded-xl space-y-3">
                  <h3 className="font-bold text-sm text-slate-200">API Documentation</h3>
                  <pre className="text-[10px] text-slate-400 font-mono bg-slate-950 p-4 rounded-lg overflow-x-auto leading-relaxed border border-slate-850">
{`GET  /api/traffic
GET  /api/predictions
GET  /api/accidents/hotspots
POST /api/signals/optimize
POST /api/emergency-route
POST /api/reports
POST /api/assistant/query
WS   /api/live/traffic-stream`}
                  </pre>
                </div>

                {/* Database schemas */}
                <div className="glass-panel p-5 rounded-xl space-y-3">
                  <h3 className="font-bold text-sm text-slate-200">Database Schema Design</h3>
                  <pre className="text-[10px] text-slate-400 font-mono bg-slate-950 p-4 rounded-lg overflow-x-auto leading-relaxed border border-slate-850">
{`users
traffic_reports
accident_records
congestion_predictions
signal_plans
emergency_requests
enforcement_detections
agent_recommendations`}
                  </pre>
                </div>

              </div>

              {/* Workflows specification */}
              <div className="glass-panel p-5 rounded-xl space-y-3">
                <h3 className="font-bold text-sm text-slate-200">Multi-Agent Workflow Protocol</h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  The TN Traffic AI system coordinates seven domain-specific agents to achieve low-latency predictions and emergency routing:
                </p>
                <ol className="text-xs space-y-2 text-slate-400 list-decimal list-inside">
                  <li><strong>Triage & Detection:</strong> Aggregates ANPR traps, citizen inputs, and loop sensors into dynamic indexes.</li>
                  <li><strong>Corridor Analysis:</strong> Computes the congestion timeline using a rolling historical matrix.</li>
                  <li><strong>Smart Signal Routing:</strong> Translates prediction index pressures into cycle overrides.</li>
                  <li><strong>Ambulance Escort:</strong> Synchronizes with police units and medical emergency trauma centers.</li>
                </ol>
              </div>

            </div>
          )}

        </main>
      </div>

      {/* Floating Chat Drawer Console */}
      {isChatOpen && (
        <div className="fixed inset-y-0 right-0 w-80 bg-slate-900 border-l border-slate-800 shadow-2xl flex flex-col z-50">
          
          <div className="p-4 bg-slate-950 border-b border-slate-800 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Bot className="w-4 h-4 text-blue-400" />
              <strong className="text-xs text-slate-200">Traffic AI Assistant</strong>
            </div>
            <button 
              onClick={() => setIsChatOpen(false)}
              className="text-slate-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {/* Chat Messages */}
          <div className="flex-1 p-4 overflow-y-auto space-y-3 text-xs">
            {chatHistory.map((chat, idx) => (
              <div 
                key={idx} 
                className={`p-3 rounded-lg leading-relaxed ${
                  chat.role === "user"
                    ? "bg-blue-600/10 text-blue-200 border border-blue-600/20 ml-6"
                    : "bg-slate-950 text-slate-350 border border-slate-850 mr-6"
                }`}
              >
                <strong>{chat.role === "user" ? "You" : "AI Agent"}</strong>
                <p className="mt-1">{chat.content}</p>
              </div>
            ))}
            {isChatLoading && (
              <div className="text-slate-500 italic animate-pulse">Assistant is reasoning...</div>
            )}
          </div>

          {/* Chat Input */}
          <form onSubmit={handleChatSend} className="p-3 bg-slate-950 border-t border-slate-800 flex gap-2">
            <input
              type="text"
              required
              value={chatMessage}
              onChange={(e) => setChatMessage(e.target.value)}
              placeholder="Ask Gemini traffic intelligence..."
              className="flex-1 px-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            />
            <button 
              type="submit"
              disabled={isChatLoading}
              className="p-2 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-800 rounded-lg text-white"
            >
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>

        </div>
      )}

    </div>
  );
}
