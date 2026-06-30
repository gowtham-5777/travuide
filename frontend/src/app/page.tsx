import Image from 'next/image';
import Link from 'next/link';

const DESTINATIONS = [
  { name: 'Kerala', query: 'Plan a 5-day Kerala backwaters trip', emoji: '🌴' },
  { name: 'Kashmir', query: 'Plan a 4-day Kashmir trip', emoji: '🏔️' },
  { name: 'Goa', query: 'Plan a 3-day Goa beach trip', emoji: '🏖️' },
  { name: 'Rajasthan', query: 'Plan a 4-day Rajasthan heritage trip', emoji: '🏰' },
  { name: 'Manali', query: 'Plan a 3-day Manali adventure trip', emoji: '⛷️' },
  { name: 'Varanasi', query: 'Plan a 2-day Varanasi spiritual trip', emoji: '🕉️' },
];

export default function Home() {
  return (
    <div className="relative flex flex-1 flex-col">
      <div className="absolute inset-0 -z-10">
        <Image
          src="/images/banner.jpg"
          alt="India travel destinations"
          fill
          className="object-cover"
          priority
        />
        <div className="absolute inset-0 bg-gradient-to-b from-violet-800/85 to-violet-500/50" />
      </div>

      <div className="flex flex-1 flex-col items-center justify-center px-4 sm:px-8 py-12 sm:py-16">
        <main className="relative z-10 max-w-3xl text-center space-y-6 text-white w-full">
          <h1 className="text-3xl sm:text-4xl md:text-5xl font-extrabold">Travuide</h1>
          <p className="text-sm sm:text-base md:text-lg text-violet-100 max-w-xl mx-auto">
            AI-powered travel planner for India. Chat to build your ideal trip across
            Kerala, Kashmir, Goa, Rajasthan, and 15+ destinations.
          </p>
          <Link
            href="/chat"
            className="inline-block bg-violet-300 text-violet-900 px-6 sm:px-8 py-3 sm:py-4 rounded-lg text-base sm:text-lg font-semibold hover:bg-violet-200 transition"
          >
            Start chatting
          </Link>

          <div className="pt-8">
            <p className="text-sm text-violet-200 mb-4">Popular destinations</p>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 max-w-lg mx-auto">
              {DESTINATIONS.map((dest) => (
                <Link
                  key={dest.name}
                  href={`/chat?q=${encodeURIComponent(dest.query)}`}
                  className="bg-white/15 backdrop-blur-sm hover:bg-white/25 transition rounded-xl p-3 sm:p-4 text-left"
                >
                  <span className="text-2xl">{dest.emoji}</span>
                  <p className="font-semibold mt-1 text-sm sm:text-base">{dest.name}</p>
                </Link>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
