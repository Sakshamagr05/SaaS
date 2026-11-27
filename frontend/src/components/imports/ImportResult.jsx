
import {
  CheckCircle2,
  AlertCircle,
  FileSpreadsheet,
  ArrowRight,
} from "lucide-react";

export default function ImportResult({
  result,
  onImportAgain,
  onViewHistory,
}) {
  if (!result) return null;

  const {
    status,
    message,
    total_orders,
    imported_count,
    rejected_count,
    imported_orders = [],
    rejected_orders = [],
  } = result;

  const isSuccess = status === "success";
  const isPartial = status === "partial_success";

  return (
    <div className="space-y-6">
      {/* Result Header */}
      <div className="rounded-xl border border-gray-200 bg-white p-8 text-center">
        <div
          className={`mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full ${
            isSuccess
              ? "bg-green-100 text-green-600"
              : isPartial
                ? "bg-amber-100 text-amber-600"
                : "bg-red-100 text-red-600"
          }`}
        >
          {isSuccess ? (
            <CheckCircle2 size={30} />
          ) : (
            <AlertCircle size={30} />
          )}
        </div>

        <h2 className="text-xl font-semibold text-gray-900">
          {isSuccess
            ? "Import Completed Successfully"
            : isPartial
              ? "Import Partially Completed"
              : "Import Failed"}
        </h2>

        <p className="mt-2 text-sm text-gray-500">
          {message}
        </p>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="Total Orders" value={total_orders} />
        <StatCard
          label="Imported"
          value={imported_count}
          color="text-green-600"
        />
        <StatCard
          label="Rejected"
          value={rejected_count}
          color="text-red-600"
        />
      </div>

      {/* Imported Orders */}
      {imported_orders.length > 0 && (
        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <div className="mb-4 flex items-center gap-2">
            <CheckCircle2 size={20} className="text-green-600" />
            <h3 className="font-semibold text-gray-900">
              Imported Orders ({imported_orders.length})
            </h3>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[500px] text-left text-sm">
              <thead className="border-b text-xs text-gray-500">
                <tr>
                  <th className="pb-3">Order Number</th>
                  <th className="pb-3">Supplier ID</th>
                  <th className="pb-3">Items</th>
                  <th className="pb-3">Status</th>
                </tr>
              </thead>

              <tbody>
                {imported_orders.map((order) => (
                  <tr
                    key={order.purchase_order_id}
                    className="border-b last:border-0"
                  >
                    <td className="py-3 font-medium text-gray-800">
                      {order.order_number}
                    </td>
                    <td className="py-3">{order.supplier_id}</td>
                    <td className="py-3">{order.total_items}</td>
                    <td className="py-3">{order.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Rejected Orders */}
      {rejected_orders.length > 0 && (
        <div className="rounded-xl border border-gray-200 bg-white p-6">
          <div className="mb-4 flex items-center gap-2">
            <AlertCircle size={20} className="text-red-600" />
            <h3 className="font-semibold text-gray-900">
              Rejected Orders ({rejected_orders.length})
            </h3>
          </div>

          <div className="space-y-3">
            {rejected_orders.map((order) => (
              <details
                key={order.order_number}
                className="rounded-lg border border-red-100 bg-red-50/40"
              >
                <summary className="cursor-pointer p-4">
                  <p className="font-medium text-gray-800">
                    {order.order_number}
                  </p>
                  <p className="mt-1 text-xs text-red-600">
                    {order.invalid_items} invalid items
                  </p>
                </summary>

                <div className="space-y-3 border-t border-red-100 p-4">
                  {order.errors.map((rowError, index) => (
                    <div key={index}>
                      <p className="text-xs font-semibold text-gray-700">
                        Row {rowError.row_number ?? "Unknown"}
                      </p>

                      {rowError.errors.map((error, errorIndex) => (
                        <p
                          key={errorIndex}
                          className="mt-1 text-sm text-red-700"
                        >
                          {error}
                        </p>
                      ))}
                    </div>
                  ))}
                </div>
              </details>
            ))}
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={onImportAgain}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <FileSpreadsheet size={17} />
          Import Another File
        </button>

        <button
          type="button"
          onClick={onViewHistory}
          className="inline-flex items-center gap-2 rounded-lg border border-gray-200 bg-white px-5 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          View Import History
          <ArrowRight size={17} />
        </button>
      </div>
    </div>
  );
}

function StatCard({ label, value, color = "text-gray-900" }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5">
      <p className="text-sm text-gray-500">{label}</p>
      <p className={`mt-1 text-xl font-semibold ${color}`}>
        {value}
      </p>
    </div>
  );
}
