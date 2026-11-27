
import { FileSpreadsheet } from "lucide-react";

export default function SheetSelector({
  sheets = [],
  selectedSheet,
  onChange,
  onContinue,
  loading = false,
}) {
  if (!sheets.length) return null;

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-6 space-y-5">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">
          Select Worksheet
        </h2>
        <p className="mt-1 text-sm text-gray-500">
          Choose the worksheet containing your purchase order data.
        </p>
      </div>

      <div>
        <label className="mb-2 block text-sm font-medium text-gray-700">
          Available Worksheets
        </label>

        <div className="relative">
          <FileSpreadsheet
            size={18}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-green-600"
          />

          <select
            value={selectedSheet ?? ""}
            onChange={(e) => onChange(e.target.value)}
            disabled={loading}
            className="w-full rounded-lg border border-gray-200 bg-white py-2.5 pl-10 pr-4 text-sm outline-none focus:border-blue-500"
          >
            {sheets.map((sheet) => (
              <option key={sheet} value={sheet}>
                {sheet}
              </option>
            ))}
          </select>
        </div>
      </div>

      <button
        type="button"
        onClick={onContinue}
        disabled={!selectedSheet || loading}
        className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? "Parsing..." : "Continue"}
      </button>
    </div>
  );
}
