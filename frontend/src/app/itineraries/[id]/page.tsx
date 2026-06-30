"use client";

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import ItineraryCard from '../../../components/ItineraryCard';
import CostBreakdownPanel from '../../../components/CostBreakdown';
import { apiFetch } from '../../../lib/api';
import type { PlanTripResponse } from '../../../types/trip';

export default function ItineraryDetail() {
  const params = useParams();
  const id = params?.id;
  const [trip, setTrip] = useState<PlanTripResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    async function load() {
      try {
        const data = await apiFetch(`/trip/${id}`);
        setTrip(data as PlanTripResponse);
      } catch {
        setTrip(null);
      }
      setLoading(false);
    }
    load();
  }, [id]);

  if (loading) {
    return (
      <div className="p-6 text-center">
        <div className="inline-block border-t-4 border-violet-600 rounded-full w-8 h-8 animate-spin" />
        <p className="mt-2 text-gray-500">Loading itinerary…</p>
      </div>
    );
  }

  if (!trip) {
    return <p className="p-6 text-center text-gray-500">Itinerary not found.</p>;
  }

  return (
    <div className="p-4 sm:p-6 max-w-3xl mx-auto w-full space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">
          {trip.days}-Day {trip.destination} Trip
        </h1>
        <p className="text-gray-500 mt-1 text-sm sm:text-base">{trip.itinerary.summary}</p>
      </div>
      <CostBreakdownPanel cost={trip.itinerary.cost} budgetInr={trip.budget_inr} />
      <ItineraryCard itinerary={trip.itinerary} />
    </div>
  );
}
