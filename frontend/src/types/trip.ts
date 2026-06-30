export interface ParseConstraints {
  budget_specified: boolean;
  days_specified: boolean;
}

export interface ParseMetadata {
  parser_version: string;
  source: string;
}

export interface ParsedTripRequest {
  destination: string;
  days: number;
  budget_inr: number | null;
  preferences: string[];
  trip_type: string | null;
  travel_group: string | null;
  raw_query: string;
  constraints: ParseConstraints;
  metadata: ParseMetadata;
}

export interface CostBreakdown {
  transport: number;
  food: number;
  tickets: number;
  total: number;
  daily: Record<string, number>;
  budget_remaining: number;
  within_budget: boolean;
}

export interface PlaceStop {
  place: string;
  place_id: string;
  category: string;
  time_slot: string;
  travel_from_prev: {
    distance_km: number;
    duration_min: number;
    transport: string;
  };
  cost_inr: number;
  rating: number;
  weather_note: string;
  tags: string[];
}

export interface ItineraryData {
  destination: string;
  days: number;
  day_plans: Record<string, PlaceStop[]>;
  cost: CostBreakdown;
  weather: Record<string, string>;
  summary: string;
}

export interface PlanTripResponse {
  trip_id: number;
  destination: string;
  days: number;
  budget_inr: number | null;
  travel_intelligence: {
    travel_style: string;
    pace: string;
    budget_sensitivity: number;
    interests: Record<string, number>;
    preferred_transport: string[];
  };
  parsed_query: ParsedTripRequest;
  itinerary: ItineraryData;
}

export interface TripSummary {
  id: number;
  destination: string;
  days: number;
  budget_inr: number | null;
  created_at: string;
}

export interface TripListResponse {
  trips: TripSummary[];
  total: number;
}
