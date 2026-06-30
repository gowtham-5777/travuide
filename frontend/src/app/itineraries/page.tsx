"use client";

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { apiFetch } from '../../lib/api';
import type { TripListResponse } from '../../types/trip';

export default function ItinerariesPage() {
  const [items, setItems] = useState<TripListResponse['trips']>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch('/trips');
        setItems((data as TripListResponse).trips);
      } catch {
        setItems([]);
      }
      setLoading(false);
    }
    load();
  }, []);

  return (
    <div className="p-4 sm:p-6 max-w-3xl mx-auto w-full">
      <h1 className="text-2xl sm:text-3xl font-bold mb-6">My Trips</h1>
      {loading ? (
        <div className="flex items-center gap-3 text-gray-500">
          <div className="border-t-4 border-violet-600 rounded-full w-6 h-6 animate-spin" />
          Loading…
        </div>
      ) : items.length === 0 ? (
        <div className="text-center py-12 bg-violet-50 rounded-xl">
          <p className="text-gray-600 mb-4">No trips saved yet.</p>
          <Link
            href="/chat"
            className="inline-block bg-violet-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-violet-700 transition"
          >
            Plan your first trip
          </Link>
        </div>
      ) : (
        <ul className="grid gap-4 sm:grid-cols-2">
          {items.map((trip) => (
            <li
              key={trip.id}
              className="bg-white shadow hover:shadow-lg transition p-4 rounded-lg border border-gray-100"
            >
              <Link href={`/itineraries/${trip.id}`} className="block">
                <h2 className="text-lg sm:text-xl font-semibold text-violet-600 hover:underline">
                  {trip.days}-Day {trip.destination}
                </h2>
              </Link>
              {trip.budget_inr && (
                <p className="text-sm mt-2 text-gray-500">
                  Budget: ₹{trip.budget_inr.toLocaleString('en-IN')}
                </p>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
