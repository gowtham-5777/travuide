import type { CostBreakdown } from '../types/trip';

interface Props {
  cost: CostBreakdown;
  budgetInr?: number | null;
}

export default function CostBreakdownPanel({ cost, budgetInr }: Props) {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-4 shadow-sm">
      <h3 className="font-semibold text-gray-800 mb-3">Cost Breakdown</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
        <div className="flex justify-between">
          <span className="text-gray-500">Transport</span>
          <span>₹{cost.transport.toLocaleString('en-IN')}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-500">Food</span>
          <span>₹{cost.food.toLocaleString('en-IN')}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-500">Tickets</span>
          <span>₹{cost.tickets.toLocaleString('en-IN')}</span>
        </div>
        <div className="flex justify-between font-semibold text-violet-700">
          <span>Total</span>
          <span>₹{cost.total.toLocaleString('en-IN')}</span>
        </div>
      </div>
      {budgetInr && (
        <p
          className={`mt-3 text-xs font-medium ${
            cost.within_budget ? 'text-green-600' : 'text-red-600'
          }`}
        >
          {cost.within_budget
            ? `₹${cost.budget_remaining.toLocaleString('en-IN')} remaining of ₹${budgetInr.toLocaleString('en-IN')} budget`
            : `Over budget by ₹${Math.abs(cost.budget_remaining).toLocaleString('en-IN')}`}
        </p>
      )}
    </div>
  );
}
