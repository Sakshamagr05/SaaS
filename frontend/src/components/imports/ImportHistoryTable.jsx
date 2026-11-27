
import { Eye, Clock, CheckCircle2, AlertCircle } from "lucide-react";

const STATUS_STYLES = {
  completed: "bg-green-50 text-green-700",
  partial_success: "bg-amber-50 text-amber-700",
  failed: "bg-red-50 text-red-700",
  processing: "bg-blue-50 text-blue-700",
};

function formatDate(date) {
  if (!date) return "—";

  return new Date(date).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default function ImportHistoryTable({
  history = [],
  loading = false,
  onView,
}) {
  if (loading) {
    return (
      <div className="rounded-xl border border-gray-200 bg-white p-10 text-center text-sm text-gray-500">
        Loading import history...
      </div>
    );
  }

  if (history.length === 0) {
    return (
      <div className="rounded-xl border border-gray-200 bg-white p-10 text-center">
        <Clock size={32} className="mx-auto mb-3 text-gray-400" />

        <h3 className="font-medium text-gray-800">
          No import history found
        </h3>

        <p className="mt-1 text-sm text-gray-500">
          Your previous purchase order imports will appear here.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[950px] text-left text-sm">
          <thead className="border-b border-gray-200 bg-gray-50 text-xs text-gray-500">
            <tr>
              <th className="px-5 py-4">Batch</th>
              <th className="px-5 py-4">File ID</th>
              <th className="px-5 py-4">Status</th>
              <th className="px-5 py-4">Total Orders</th>
              <th className="px-5 py-4">Imported</th>
              <th className="px-5 py-4">Rejected</th>
              <th className="px-5 py-4">Started At</th>
              <th className="px-5 py-4">Action</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-gray-100">
            {history.map((batch) => (
              <tr
                key={batch.id}
                className="transition-colors hover:bg-gray-50"
              >
                <td className="px-5 py-4 font-medium text-gray-900">
                  #{batch.id}
                </td>

                <td className="px-5 py-4 text-gray-600">
                  #{batch.file_id}
                </td>

                <td className="px-5 py-4">
                  <span
                    className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${
                      STATUS_STYLES[batch.status] ||
                      "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {batch.status.replaceAll("_", " ")}
                  </span>
                </td>

                <td className="px-5 py-4 text-gray-700">
                  {batch.total_orders}
                </td>

                <td className="px-5 py-4 font-medium text-green-600">
                  <span className="inline-flex items-center gap-1">
                    <CheckCircle2 size={14} />
                    {batch.imported_count}
                  </span>
                </td>

                <td className="px-5 py-4 font-medium text-red-600">
                  <span className="inline-flex items-center gap-1">
                    <AlertCircle size={14} />
                    {batch.rejected_count}
                  </span>
                </td>

                <td className="px-5 py-4 whitespace-nowrap text-gray-600">
                  {formatDate(batch.started_at)}
                </td>

                <td className="px-5 py-4">
                  <button
                    type="button"
                    onClick={() => onView(batch)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-gray-200 px-3 py-2 text-xs font-medium text-gray-700 hover:bg-gray-50"
                  >
                    <Eye size={15} />
                    View Details
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
