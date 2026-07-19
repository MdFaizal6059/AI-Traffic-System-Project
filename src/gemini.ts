import { GoogleGenerativeAI } from "@google/generative-ai";
import { CommandCenterState } from "./types";

/**
 * Perform a query using either the client-side live Gemini API (if key is set) 
 * or a smart, state-aware mock traffic intelligence parser.
 */
export async function queryTrafficAssistant(
  message: string,
  state: CommandCenterState
): Promise<string> {
  const customKey = localStorage.getItem("GEMINI_API_KEY") || "";
  
  if (customKey.trim().startsWith("AIzaSy")) {
    try {
      const genAI = new GoogleGenerativeAI(customKey);
      // Using gemini-2.5-flash as specified
      const model = genAI.getGenerativeModel({ model: "gemini-2.5-flash" });
      
      const prompt = `
You are TN Traffic AI, the official state-wide AI Traffic Intelligence Assistant for Tamil Nadu (Smart Mobility Mission 2035).
Answer the user's traffic query using the provided real-time state JSON. Keep your response professional, precise, actionable, and under 4 sentences.
Always refer to specific roads and metrics from the JSON if applicable.

User Query: "${message}"

Current Selected District: ${state.selected_district}
Forecast Horizon: ${state.horizon}
Real-Time State JSON:
${JSON.stringify({
  district: state.selected_district,
  horizon: state.horizon,
  congestion_index: state.congestion_prediction.predicted_congestion_index,
  likely_congested_roads: state.congestion_prediction.likely_roads,
  emergency_route: state.emergency_route,
  accident_hotspots: state.accident_hotspots,
  signal_plans: state.signal_plans,
  weather_impact: state.weather_impact,
  enforcement: state.enforcement_metrics,
})}
`;
      const result = await model.generateContent(prompt);
      const response = await result.response;
      return response.text() || "Unable to retrieve text from Gemini response.";
    } catch (error: any) {
      console.error("Gemini Live API error:", error);
      return `[Gemini API Error: ${error.message}]. Falling back to local intelligence...\n\n` + mockTrafficReply(message, state);
    }
  }

  // Fallback to state-aware mock reply
  return mockTrafficReply(message, state);
}

function mockTrafficReply(message: string, state: CommandCenterState): string {
  const clean = message.toLowerCase().trim();
  const district = state.selected_district;
  const pred = state.congestion_prediction;
  const weather = state.weather_impact;
  const emergency = state.emergency_route;
  const hotspot = state.accident_hotspots[0];
  const signals = state.signal_plans;

  if (clean.includes("ambulance") || clean.includes("emergency") || clean.includes("hospital") || clean.includes("route")) {
    return `Emergency Response Agent recommendation for ${district}: Route dispatch from ${emergency.incident_location} to ${emergency.hospital} is set via [${emergency.recommended_route.join(" -> ")}]. Estimated ETA is ${emergency.eta_min} mins, saving ${emergency.time_saved_min} mins compared to standard routes. Actions active: ${emergency.actions.join(", ")}.`;
  }

  if (clean.includes("accident") || clean.includes("hotspot") || clean.includes("risk") || clean.includes("safety") || clean.includes("crash")) {
    if (hotspot) {
      return `Accident Triage Agent report for ${district}: The highest risk junction is "${hotspot.junction}" on ${hotspot.road} (Fatality Risk: ${hotspot.fatality_risk_score}/100, Crash Prob: ${(hotspot.accident_probability * 100).toFixed(0)}%). Main risk drivers: ${hotspot.drivers.join(", ")}. Staged interventions: ${hotspot.interventions.join(", ")}.`;
    }
    return `No critical accident hotspots registered for ${district} under the current scenario. General statewide risk score is moderate at ${state.analytics.road_risk_score}/100.`;
  }

  if (clean.includes("rain") || clean.includes("weather") || clean.includes("flood") || clean.includes("water") || clean.includes("monsoon")) {
    return `Weather Impact Agent report: Rain risk in ${district} is ${weather.rain_risk}/100, and flood risk is ${weather.flood_risk}/100. Affected routes: ${weather.affected_routes.length ? weather.affected_routes.join(", ") : "none currently reported"}. Actionable recommendation: ${weather.recommendation}`;
  }

  if (clean.includes("signal") || clean.includes("timing") || clean.includes("timing") || clean.includes("green") || clean.includes("cycle")) {
    const plans = signals.filter(p => p.district === district);
    if (plans.length > 0) {
      const p = plans[0];
      return `Smart Signal Agent timing update for ${district}: Corridor "${p.corridor}" recommended cycle adjustment is ${p.current_cycle_sec}s -> ${p.recommended_cycle_sec}s with a green-wave offset of ${p.green_wave_offset_sec}s. Expected delay reduction: ${p.expected_delay_reduction_pct}%. Reasoning: ${p.explanation}`;
    }
    return `Smart Signal Agent timing update: Currently, signal controllers in ${district} are operating within baseline tolerances. High congestion is anticipated on ${pred.likely_roads.slice(0, 2).join(" and ")}, and adaptive override is scheduled.`;
  }

  if (clean.includes("congest") || clean.includes("jam") || clean.includes("crowd") || clean.includes("heavy") || clean.includes("traffic")) {
    return `Congestion Prediction Agent (${state.horizon} horizon): In ${district}, the index is forecasted at ${pred.predicted_congestion_index}/100 (Probability: ${(pred.probability * 100).toFixed(0)}%). High-impact corridors include: ${pred.likely_roads.join(", ")}. Recommended action: ${pred.recommended_actions.join(", ")}.`;
  }

  if (clean.includes("enforce") || clean.includes("helmet") || clean.includes("police") || clean.includes("fine") || clean.includes("speed")) {
    const helmets = state.enforcement_metrics.find(m => m.label.toLowerCase().includes("helmet"));
    const wrongSide = state.enforcement_metrics.find(m => m.label.toLowerCase().includes("wrong-side"));
    return `Traffic Enforcement Agent: High priority surveillance active on ${helmets?.priority_roads.slice(0, 2).join(" and ")}. ANPR speed traps and helmet violations detections are up by ${helmets?.change_pct}% this week. In ${district}, wrong-side driving is monitored on ${wrongSide?.priority_roads.slice(0, 2).join(" and ")}.`;
  }

  // General reply
  return `TN Traffic AI assistant online. Real-time snapshot for ${district} shows a congestion index of ${pred.predicted_congestion_index}/100, active incidents: ${state.incidents.filter(i => i.district === district).length}, and emergency response times holding at ${state.weather_impact.rain_risk > 50 ? "slightly elevated" : "normal"} rates. Ask me about "accidents", "weather", "emergency routes", or "signal timing" for deep agent reasoning.`;
}
