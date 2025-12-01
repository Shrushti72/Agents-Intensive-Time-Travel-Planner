from pydantic import BaseModel, Field
from typing import List, Optional
import time 
import random
import json
from datetime import datetime, timedelta


# Defines the structured data passed between agents.

class PointOfInterest(BaseModel):
    name: str = Field(description="Name of the location, e.g., 'Louvre Museum'.")
    address: str = Field(description="Physical address for mapping.")
    category: str = Field(description="Type of location (e.g., History, Art).")
    duration_minutes: int = Field(description="Estimated time needed at this location.")
    booking_link: Optional[str] = Field(None, description="A relevant booking or information link.")
    # This is calculated by the Optimizer Agent
    travel_time_to_next_poi: Optional[int] = Field(None, description="Optimized travel time in minutes to the next POI.")

class DayItinerary(BaseModel):
    day_number: int
    date: str
    points_of_interest: List[PointOfInterest]
    weather_forecast: Optional[str] = Field(None, description="Brief forecast for the day.")

class FinalTripItinerary(BaseModel):
    trip_title: str
    destination: str
    duration_days: int
    daily_plans: List[DayItinerary]


# Simulating the session service to store the evolving state across agents.

class InMemorySessionService:
    def __init__(self):
        self.state = {}
    
    def set_state(self, key, data):
        """Stores the current itinerary state."""
        self.state[key] = data
    
    def get_state(self, key):
        """Retrieves the current itinerary state."""
        return self.state.get(key)

SESSION = InMemorySessionService() 



# AGENT 1: The Travel Curator Agent 

class TravelCuratorAgent:
    def __init__(self):
        self.name = "Travel Curator Agent (Gemini-Powered)"

    def run(self, user_prompt: str, destination: str, start_date: str, duration: int):
        print(f"[{self.name}] 🤖 Starting content generation for {destination}...")
        
        
        # The prompt relies on Gemini's reasoning to match interests to POIs and structure data.
        llm_prompt = f"""
        Plan a {duration}-day trip to {destination} starting on {start_date} based on the user's interests: "{user_prompt}".
        For each day, suggest 3-4 sequential points of interest (POI). 
        Fill the 'name', 'address', 'category', and 'duration_minutes' fields for each POI.
        Estimate duration based on a typical visit. Do NOT fill 'travel_time_to_next_poi', 'booking_link', or 'weather_forecast'.
        Generate the output strictly as a JSON object adhering to the FinalTripItinerary schema.
        """
        
        raw_itinerary_data = {
            "trip_title": f"The Optimized {destination} Adventure",
            "destination": destination,
            "duration_days": duration,
            "daily_plans": [
                {
                    "day_number": 1,
                    "date": "2025-12-15",
                    "points_of_interest": [
                        {"name": "Louvre Museum", "address": "Rue de Rivoli", "category": "Art", "duration_minutes": 150},
                        {"name": "Tuileries Garden", "address": "Place de la Concorde", "category": "Leisure", "duration_minutes": 60},
                        {"name": "Angelina (Cafe)", "address": "Rue de Rivoli 226", "category": "Food/Bakery", "duration_minutes": 60},
                    ]
                }
            ]
        }
        
        #Validate and store
        
        raw_itinerary = FinalTripItinerary(**raw_itinerary_data)
        SESSION.set_state("raw_itinerary", raw_itinerary)
        print(f"[{self.name}] ✅ Raw itinerary generated and saved to session.")
        return True


# AGENT 2: The Time-Optimizer Agent 

class TimeOptimizerAgent:
    def __init__(self):
        self.name = "Time Optimizer Agent (Maps Tool)"
        
    def use_maps_tool(self, poi1_address, poi2_address):
        time.sleep(0.01) 
        return random.randint(15, 45) 
        
    def run(self):
        print(f"[{self.name}] 🗺️ Starting route optimization...")
        raw_itinerary: FinalTripItinerary = SESSION.get_state("raw_itinerary")
            
        optimized_plans = []
        for day_plan in raw_itinerary.daily_plans:
            pois = day_plan.points_of_interest
            
            # Calculates travel time between adjacent POIs in the sequence
            for i in range(len(pois)):
                current_poi = pois[i]
                
                if i < len(pois) - 1:
                    next_poi = pois[i+1]
                    travel_time = self.use_maps_tool(current_poi.address, next_poi.address)
                    current_poi.travel_time_to_next_poi = travel_time
                else:
                    current_poi.travel_time_to_next_poi = 0 
                    
            optimized_plans.append(DayItinerary(
                day_number=day_plan.day_number,
                date=day_plan.date,
                points_of_interest=pois,
            ))
            
        optimized_itinerary = FinalTripItinerary(
            trip_title=raw_itinerary.trip_title,
            destination=raw_itinerary.destination,
            duration_days=raw_itinerary.duration_days,
            daily_plans=optimized_plans
        )
        SESSION.set_state("optimized_itinerary", optimized_itinerary)
        print(f"[{self.name}] ✅ Route optimization complete and saved to session.")
        return True


# AGENT 3: The Booking & Info Agent

class BookingInfoAgent:
    def __init__(self):
        self.name = "Booking & Info Agent (Search Tool)"

    def run(self):
        print(f"[{self.name}] 📰 Finalizing booking links and weather...")
        optimized_itinerary: FinalTripItinerary = SESSION.get_state("optimized_itinerary")
        
        # Adds final details using simulated Google Search
        for day_plan in optimized_itinerary.daily_plans:
            day_plan.weather_forecast = random.choice(["Sunny and 18°C", "Cloudy, high chance of rain", "Perfect travel weather"])
            
            for poi in day_plan.points_of_interest:
                poi.booking_link = f"https://www.google.com/search?q={poi.name}+tickets+booking"
        
        SESSION.set_state("final_itinerary", optimized_itinerary)
        print(f"[{self.name}] ✅ Final itinerary complete!")
        return optimized_itinerary
    

def format_time(minutes):
    """Utility function to format total minutes into HH:MM time string."""
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"

def run_capstone_project(user_interests, destination, start_date, duration):
    """Manages the sequential execution of the multi-agent system."""
    
    # 1. Initialize Agents
    curator = TravelCuratorAgent()
    optimizer = TimeOptimizerAgent()
    booker = BookingInfoAgent()
    
    print("\n" + "="*50)
    print("      --- STARTING TIME-TRAVEL TRIP PLANNER AGENT ---")
    print("="*50 + "\n")
    
    # 2. Sequential Execution (A -> B -> C)
    if curator.run(user_interests, destination, start_date, duration):
        if optimizer.run():
            final_itinerary = booker.run()
            
           # Final Output
            print("\n" + "#"*50)
            print(f"## {final_itinerary.trip_title} in {final_itinerary.destination} (Optimal Route)")
            print("#"*50)
            
            for day in final_itinerary.daily_plans:
                print(f"\n### Day {day.day_number}: {day.date}")
                print(f"**Forecast:** {day.weather_forecast}")
                
                # Start the day at 9:00 AM (540 minutes from midnight)
                current_time_minutes = 9 * 60 
                
                for poi in day.points_of_interest:
                    start_time_str = format_time(current_time_minutes)
                    
                    # Calculate end time based on activity duration
                    end_time_minutes = current_time_minutes + poi.duration_minutes
                    end_time_str = format_time(end_time_minutes)
                    
                    print(f"* **{start_time_str} - {end_time_str}**: **{poi.name}** ({poi.category})")
                    print(f"  > Activity Duration: {poi.duration_minutes} min")
                    print(f"  > **Optimal Travel to Next Stop:** {poi.travel_time_to_next_poi} min")
                    print(f"  > [Booking/Info Link]({poi.booking_link})")
                    
                    
                    current_time_minutes = end_time_minutes + (poi.travel_time_to_next_poi or 0)
                    
            print("\n" + "="*50)
            print("      --- AGENT EXECUTION COMPLETE ---")
            print("="*50)

# User Input
USER_INTERESTS = "Art, history, and finding the best local bakeries"
DESTINATION = "Paris, France"
START_DATE = "2025-12-15"
DURATION = 1 # Keep it short for a quick, focused demo.

run_capstone_project(USER_INTERESTS, DESTINATION, START_DATE, DURATION)