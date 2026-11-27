
import { useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  FileSpreadsheet,
  CheckCircle2,
  AlertCircle,
  Clock,
} from "lucide-react";

import { useImports } from "../hooks/useImports";
import { ACCOUNT_ID } from "../config";

const STATUS_STYLES = {
  completed: "bg-green-50 text-green-700",
  partial_success: "bg-amber-50 text-amber-700",
  failed: "bg-red-50 text-red-700",
  processing: "bg-blue-50 text-blue-700",
};

export default function ImportBatchDetails() {
  const { batchId } = useParams();
  const navigate = useNavigate();

  const {
    batchDetail,
    batchErrors,
    loading,
    error,
    fetchBatchDetail,
    fetchBatchErrors,
  } = useImports(ACCOUNT_ID);

  useEffect(() => {
    const loadDetails = async () => {
      try {
        await Promise.all([
          fetchBatchDetail(Number(batchId)),
          fetchBatchErrors(Number(batchId)),
        ]);
      } catch (err) {
        console.error("Failed to load batch details:", err);
      }
    };

    loadDetails();
  }, [batchId]);

  const formatDate = (date) => {
    if (!date) return "—";

    return new Date(date).toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });
  };

  if (loading && !batchDetail) {
    return (
      <div className="rounded-xl border border-gray-200 bg-white p-10 text-center text-sm text-gray-500">
        Loading import details...
      </div>
    );
  }

  if (error || !batchDetail) {
    return (
      <div className="space-y-4">
        <button
          onClick={() => navigate("/import-history")}
          className="inline-flex items-center gap-2 text-sm text-gray-600 hover:text-blue-600"
        >
          <ArrowLeft size={17} />
          Back to Import History
        </button>

        <div className="rounded-lg bg-red-50 p-4 text-sm text-red-700">
          {typeof error === "string" ? error : "Import batch not found."}
        </div>
      </div>
    );
  }

  const batch = batchDetail;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <button
            onClick={() => navigate("/import-history")}
            className="mb-3 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-blue-600"
          >
            <ArrowLeft size={16} />
            Back to Import History
          </button>

          <h1 className="text-2xl font-bold text-gray-900">
            Import Batch #{batch.id}
          </h1>

          <p className="mt-1 text-sm text-gray-500">
            Detailed information about this import operation.
          </p>
        </div>

        <span
          className={`w-fit rounded-full px-3 py-1.5 text-xs font-medium ${
            STATUS_STYLES[batch.status] || "bg-gray-100 text-gray-600"
          }`}
        >
          {batch.status.replaceAll("_", " ")}
        </span>
      </div>

      {/* Batch Information */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <h2 className="mb-5 font-semibold text-gray-900">
          Batch Information
        </h2>

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <InfoItem label="Batch ID" value={`#${batch.id}`} />
          <InfoItem label="File ID" value={`#${batch.file_id}`} />
          <InfoItem label="Import Type" value={batch.import_type} />
          <InfoItem label="Started At" value={formatDate(batch.started_at)} />
          <InfoItem label="Completed At" value={formatDate(batch.completed_at)} />
          <InfoItem label="Created At" value={formatDate(batch.created_at)} />
        </div>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard
          label="Total Rows"
          value={batch.total_rows}
          icon={<FileSpreadsheet size={19} />}
        />

        <StatCard
          label="Total Orders"
          value={batch.total_orders}
          icon={<Clock size={19} />}
        />

        <StatCard
          label="Imported"
          value={batch.imported_count}
          icon={<CheckCircle2 size={19} />}
          color="text-green-600"
        />

        <StatCard
          label="Rejected"
          value={batch.rejected_count}
          icon={<AlertCircle size={19} />}
          color="text-red-600"
        />
      </div>

      {/* Errors */}
      <div className="rounded-xl border border-gray-200 bg-white p-6">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="font-semibold text-gray-900">
              Import Errors
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Errors recorded during this import operation.
            </p>
          </div>

          <span className="rounded-full bg-red-50 px-3 py-1 text-xs font-medium text-red-700">
            {batchErrors.length} Errors
          </span>
        </div>

        {batchErrors.length === 0 ? (
          <div className="py-8 text-center">
            <CheckCircle2
              size={32}
              className="mx-auto mb-3 text-green-600"
            />
            <p className="text-sm font-medium text-gray-800">
              No import errors found
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {batchErrors.map((item) => (
              <div
                key={item.id}
                className="rounded-lg border border-red-100 bg-red-50/40 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <p className="font-medium text-gray-900">
                      {item.order_number || "Unknown Order"}
                    </p>

                    <p className="mt-1 text-xs text-gray-500">
                      Error ID: #{item.id}
                      {item.row_number != null &&
                        ` · Row: ${item.row_number}`}
                    </p>
                  </div>

                  <span className="rounded-full bg-red-100 px-2.5 py-1 text-xs font-medium capitalize text-red-700">
                    {item.error_type}
                  </span>
                </div>

                <p className="mt-3 text-sm text-red-700">
                  {item.error_message}
                </p>

                {item.error_details && (
                  <details className="mt-3">
                    <summary className="cursor-pointer text-xs font-medium text-gray-600">
                      View additional error details
                    </summary>

                    <pre className="mt-2 overflow-x-auto rounded-lg bg-white p-3 text-xs text-gray-700">
                      {JSON.stringify(item.error_details, null, 2)}
                    </pre>
                  </details>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function InfoItem({ label, value }) {
  return (
    <div>
      <p className="text-xs text-gray-500">{label}</p>
      <p className="mt-1 text-sm font-medium text-gray-800">
        {value ?? "—"}
      </p>
    </div>
  );
}

function StatCard({ label, value, icon, color = "text-gray-900" }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5">
      <div className="mb-3 text-gray-400">{icon}</div>
      <p className="text-sm text-gray-500">{label}</p>
      <p className={`mt-1 text-xl font-semibold ${color}`}>
        {value}
      </p>
    </div>
  );
}
