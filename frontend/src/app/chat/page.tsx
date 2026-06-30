"use client";

import { useState, useRef, useEffect, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import ChatBubble from '../../components/ChatBubble';
import ChatInput from '../../components/ChatInput';
import ItineraryCard from '../../components/ItineraryCard';
import ItinerarySkeleton from '../../components/ItinerarySkeleton';
import CostBreakdownPanel from '../../components/CostBreakdown';
import { apiFetch } from '../../lib/api';
import type { PlanTripResponse } from '../../types/trip';

const SUGGESTED_PROMPTS = [
  'Plan a 5-day Kerala backwaters trip with nature and food',
  'Plan a 4-day Kashmir honeymoon with adventure',
  'Plan a 3-day Goa trip under ₹15000 with beaches and nightlife',
  'Plan a 4-day Rajasthan trip covering Jaipur and culture',
];

type Message =
  | { from: 'user'; text: string }
  | { from: 'bot'; text: string; trip?: PlanTripResponse };

export default function ChatPage() {
  return (
    <Suspense>
      <ChatPageContent />
    </Suspense>
  );
}

function ChatPageContent() {
  const searchParams = useSearchParams();
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const listRef = useRef<HTMLDivElement>(null);

  const appendMessage = (msg: Message) => setMessages((m) => [...m, msg]);

  const sendMessage = async (text: string) => {
    appendMessage({ from: 'user', text });
    setLoading(true);
    setError(null);

    try {
      const data = await apiFetch('/plan-trip', {
        method: 'POST',
        body: JSON.stringify({ query: text }),
      });
      appendMessage({
        from: 'bot',
        text: `Here's your ${data.days}-day ${data.destination} itinerary! Total cost: ₹${data.itinerary.cost.total.toLocaleString('en-IN')}`,
        trip: data as PlanTripResponse,
      });
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Error contacting server';
      setError(msg);
      appendMessage({ from: 'bot', text: `Sorry, I couldn't plan that trip: ${msg}` });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (listRef.current) listRef.current.scrollTop = listRef.current.scrollHeight;
  }, [messages, loading]);

  useEffect(() => {
    const q = searchParams.get('q');
    if (q && messages.length === 0 && !loading) {
      sendMessage(q);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  return (
    <div className="flex flex-col flex-1 min-h-0">
      <div ref={listRef} className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4 bg-zinc-50">
        {messages.length === 0 && (
          <div className="max-w-2xl mx-auto mt-4 sm:mt-8 space-y-4">
            <p className="text-center text-gray-500 text-sm sm:text-base">
              Ask me to plan a trip anywhere in India. Try one of these:
            </p>
            <div className="flex flex-wrap gap-2 justify-center">
              {SUGGESTED_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => sendMessage(prompt)}
                  disabled={loading}
                  className="text-left text-xs sm:text-sm px-3 py-2 rounded-full border border-violet-200 bg-white text-violet-700 hover:bg-violet-50 hover:border-violet-300 transition disabled:opacity-50"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m, idx) => (
          <div key={idx}>
            <ChatBubble from={m.from} text={m.text} />
            {m.from === 'bot' && m.trip && (
              <div className="mt-3 ml-0 sm:ml-2 space-y-3 max-w-2xl">
                <CostBreakdownPanel cost={m.trip.itinerary.cost} budgetInr={m.trip.budget_inr} />
                <ItineraryCard itinerary={m.trip.itinerary} />
                <Link
                  href={`/itineraries/${m.trip.trip_id}`}
                  className="inline-block text-sm text-violet-600 hover:underline"
                >
                  View saved trip →
                </Link>
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="max-w-2xl">
            <ItinerarySkeleton />
          </div>
        )}
      </div>
      {error && (
        <div className="px-4 py-2 bg-red-50 text-red-600 text-sm border-t border-red-100">{error}</div>
      )}
      <div className="p-4 border-t bg-white shrink-0">
        <ChatInput onSend={sendMessage} disabled={loading} />
      </div>
    </div>
  );
}
