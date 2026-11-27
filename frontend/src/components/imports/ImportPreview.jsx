
import {
  CheckCircle2,
  AlertCircle,
  FileSpreadsheet,
  IndianRupee,
} from "lucide-react";

export default function ImportPreview({
  preview,
  onImport,
  loading = false,
}) {
  if (!preview) return null;

  const {
    accepted_orders = [],
    rejected_orders = [],
    rows_without_order_number = [],
    total_orders = 0,
    accepted_count = 0,
    rejected_count = 0,
    total_rows = 0,
  } = preview;

  const formatCurrency = (amount) =>
    new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 2,
    }).format(Number(amount || 0));

  return (
    <div className="space-y-6">
      {/* Summary */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-5">
          <h2 className="text-lg font-semibold text-gray-900">
            Import Preview
          </h2>
          <p className="mt-1 text-sm text-gray-500">
            Review the purchase orders before importing them.
          </p>
        </div>

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <SummaryCard label="Total Rows" value={total_rows} />
          <SummaryCard label="Total Orders" value={total_orders} />
          <SummaryCard
            label="Accepted"
            value={accepted_count}
            color="text-green-600"
          />
          <SummaryCard
            label="Rejected"
            value={rejected_count}
            color="text-red-600"
          />
        </div>
      </div>

      {/* Accepted Orders */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-4 flex items-center gap-2">
          <CheckCircle2 className="text-green-600" size={20} />
          <h3 className="font-semibold text-gray-900">
            Accepted Orders ({accepted_orders.length})
          </h3>
        </div>

        {accepted_orders.length === 0 ? (
          <p className="text-sm text-gray-500">
            No orders are ready for import.
          </p>
        ) : (
          <div className="space-y-3">
            {accepted_orders.map((order) => (
              <details
                key={order.order_number}
                className="rounded-lg border border-green-100 bg-green-50/40"
              >
                <summary className="cursor-pointer p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <p className="font-medium text-gray-900">
                        {order.order_number}
                      </p>
                      <p className="text-xs text-gray-500">
                        {order.total_items} items · {order.status}
                      </p>
                    </div>

                    <span className="text-xs font-medium text-green-700">
                      Ready to import
                    </span>
                  </div>
                </summary>

                <div className="overflow-x-auto border-t border-green-100 p-4">
                  <table className="w-full min-w-[600px] text-left text-sm">
                    <thead className="text-xs text-gray-500">
                      <tr>
                        <th className="pb-2">Material</th>
                        <th className="pb-2">Quantity</th>
                        <th className="pb-2">Unit</th>
                        <th className="pb-2">Unit Price</th>
                        <th className="pb-2">Supplier</th>
                      </tr>
                    </thead>

                    <tbody>
                      {order.items.map((item, index) => (
                        <tr key={`${item.material_id}-${index}`}>
                          <td className="py-2 font-medium text-gray-800">
                            {item.material_name}
                          </td>
                          <td className="py-2">
                            {item.ordered_quantity}
                          </td>
                          <td className="py-2">{item.unit}</td>
                          <td className="py-2">
                            {formatCurrency(item.unit_price)}
                          </td>
                          <td className="py-2">{item.supplier_name}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </details>
            ))}
          </div>
        )}
      </div>

      {/* Rejected Orders */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-4 flex items-center gap-2">
          <AlertCircle className="text-red-600" size={20} />
          <h3 className="font-semibold text-gray-900">
            Rejected Orders ({rejected_orders.length})
          </h3>
        </div>

        {rejected_orders.length === 0 ? (
          <p className="text-sm text-gray-500">
            No rejected orders.
          </p>
        ) : (
          <div className="space-y-3">
            {rejected_orders.map((order) => (
              <details
                key={order.order_number}
                className="rounded-lg border border-red-100 bg-red-50/40"
              >
                <summary className="cursor-pointer p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <p className="font-medium text-gray-900">
                        {order.order_number}
                      </p>
                      <p className="text-xs text-gray-500">
                        {order.total_items} items · {order.invalid_items} invalid
                      </p>
                    </div>

                    <span className="text-xs font-medium text-red-700">
                      Rejected
                    </span>
                  </div>
                </summary>

                <div className="space-y-3 border-t border-red-100 p-4">
                  {order.errors.map((rowError, index) => (
                    <div key={index}>
                      <p className="mb-1 text-xs font-semibold text-gray-700">
                        Row {rowError.row_number ?? "Unknown"}
                      </p>

                      <ul className="list-inside list-disc space-y-1 text-sm text-red-700">
                        {rowError.errors.map((message, errorIndex) => (
                          <li key={errorIndex}>{message}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </details>
            ))}
          </div>
        )}
      </div>

      {/* Rows without order number */}
      {rows_without_order_number.length > 0 && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
          <h3 className="mb-3 font-semibold text-amber-800">
            Rows Without Order Number ({rows_without_order_number.length})
          </h3>

          {rows_without_order_number.map((row, index) => (
            <div key={index} className="mb-2 text-sm text-amber-800">
              <p className="font-medium">Row {row.row_number}</p>
              {row.errors.map((message, errorIndex) => (
                <p key={errorIndex}>{message}</p>
              ))}
            </div>
          ))}
        </div>
      )}

      {/* Import Action */}
      <div className="flex flex-col justify-between gap-3 rounded-xl border border-gray-200 bg-white p-5 sm:flex-row sm:items-center">
        <div>
          <p className="font-medium text-gray-900">
            Ready to import?
          </p>
          <p className="text-sm text-gray-500">
            Only accepted purchase orders will be imported.
          </p>
        </div>

        <button
          type="button"
          onClick={onImport}
          disabled={loading || accepted_count === 0}
          className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? "Importing..." : `Import ${accepted_count} Orders`}
        </button>
      </div>
    </div>
  );
}

function SummaryCard({ label, value, color = "text-gray-900" }) {
  return (
    <div className="rounded-lg border border-gray-100 p-4">
      <p className="text-xs text-gray-500">{label}</p>
      <p className={`mt-1 text-xl font-semibold ${color}`}>
        {value}
      </p>
    </div>
  );
}
