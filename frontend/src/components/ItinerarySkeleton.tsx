export default function ItinerarySkeleton() {
  return (
    <div className="space-y-4 animate-pulse">
      <div className="bg-violet-50 rounded-lg h-12 w-full" />
      <div className="bg-white border border-gray-200 rounded-xl p-4 space-y-3">
        <div className="h-5 bg-gray-200 rounded w-1/3" />
        <div className="space-y-2">
          <div className="h-4 bg-gray-100 rounded w-full" />
          <div className="h-4 bg-gray-100 rounded w-4/5" />
          <div className="h-4 bg-gray-100 rounded w-3/5" />
        </div>
      </div>
      <div className="bg-white border border-gray-200 rounded-xl p-4 space-y-3">
        <div className="h-5 bg-gray-200 rounded w-1/4" />
        <div className="space-y-2">
          <div className="h-4 bg-gray-100 rounded w-full" />
          <div className="h-4 bg-gray-100 rounded w-2/3" />
        </div>
      </div>
    </div>
  );
}
