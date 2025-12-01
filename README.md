
 # 🧭 The "Time-Travel" Trip Planner Agent: Multi-Agent System for Optimal Itineraries

**Subtitle:** A Concierge Agent leveraging sequential LLM reasoning and mapping tools to generate chronologically optimized, day-by-day travel plans.

---

## 1. Project Pitch and Value Proposition

* **Submission Track:** **Concierge Agents**
* **Problem:** Traditional trip planning is inefficient. Users get lists of POIs but struggle to sequence them logically, leading to wasted time on transit and backtracking.
* **Solution:** I built the **Time-Travel Trip Planner**, a multi-agent system that not only suggests attractions but uses simulated real-time mapping to calculate optimal travel times, producing a **time-stamped, efficient itinerary** for maximum enjoyment.
* **Value:** This agent reduces itinerary creation time from hours to minutes and guarantees a geographically sound travel path.

---

## 2. Agent Architecture Overview

Our system uses a **Sequential Multi-Agent** workflow.  The output of one agent serves as the structured input for the next, ensuring a robust, step-by-step planning process.

1.  **Travel Curator Agent (Gemini-Powered):** Reads user interests and dates. Generates the raw list of Points of Interest (POIs).
2.  **Time-Optimizer Agent (Tool User):** Takes the raw list and uses simulated **Maps** routing tool to calculate the shortest travel time between POIs, updating the itinerary with optimal sequencing and travel duration.
3.  **Booking & Info Agent:** Adds final details using simulated **Search** tool (e.g., weather forecast, booking links) and formats the final output.