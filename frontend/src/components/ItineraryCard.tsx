"use client";

import { useState } from 'react';
import type { ItineraryData } from '../types/trip';

interface Props {
  itinerary: ItineraryData;
}

export default function ItineraryCard({ itinerary }: Props) {
  const dayKeys = Object.keys(itinerary.day_plans).sort();
  const [expandedDays, setExpandedDays] = useState<Set<string>>(new Set(dayKeys));

  const toggleDay = (day: string) => {
    setExpandedDays((prev) => {
      const next = new Set(prev);
      if (next.has(day)) next.delete(day);
      else next.add(day);
      return next;
    });
  };

  return (
    <div className="space-y-4">
      {itinerary.summary && (
        <p className="text-sm text-gray-600 bg-violet-50 p-3 rounded-lg">{itinerary.summary}</p>
      )}
      {dayKeys.map((day) => {
        const isExpanded = expandedDays.has(day);
        const stops = itinerary.day_plans[day] ?? [];
        return (
          <div key={day} className="bg-white border border-gray-200 rounded-xl shadow-sm overflow-hidden">
            <button
              type="button"
              onClick={() => toggleDay(day)}
              className="w-full flex justify-between items-center p-4 text-left hover:bg-gray-50 transition md:cursor-default"
            >
              <h3 className="font-semibold text-violet-700 capitalize">
                {day.replace('day', 'Day ')}
                <span className="ml-2 text-xs font-normal text-gray-400">
                  ({stops.length} stops)
                </span>
              </h3>
              <div className="flex items-center gap-2">
                {itinerary.weather[day] && (
                  <span className="text-xs text-gray-500 hidden sm:inline">
                    {itinerary.weather[day]}
                  </span>
                )}
                <span className="md:hidden text-violet-500 text-sm">
                  {isExpanded ? '−' : '+'}
                </span>
              </div>
            </button>
            <ol className={`space-y-3 px-4 pb-4 ${isExpanded ? 'block' : 'hidden md:block'}`}>
              {stops.map((stop, idx) => (
                <li key={stop.place_id} className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-violet-100 text-violet-700 text-xs flex items-center justify-center font-medium">
                    {idx + 1}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-gray-900">{stop.place}</p>
                    <p className="text-xs text-gray-500 mt-0.5">
                      {stop.time_slot} · ₹{stop.cost_inr} · ★ {stop.rating}
                    </p>
                    {stop.travel_from_prev.transport !== '—' && (
                      <p className="text-xs text-gray-400 mt-0.5">
                        {stop.travel_from_prev.transport} · {stop.travel_from_prev.distance_km} km ·{' '}
                        {stop.travel_from_prev.duration_min} min
                      </p>
                    )}
                  </div>
                </li>
              ))}
            </ol>
          </div>
        );
      })}
    </div>
  );
}
