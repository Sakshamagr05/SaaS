
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { History, RefreshCw } from "lucide-react";

import { useImports } from "../hooks/useImports";
import { ACCOUNT_ID } from "../config";

import ImportHistoryTable from "../components/imports/ImportHistoryTable";

export default function ImportHistory() {
  const navigate = useNavigate();

  const {
    history,
    loading,
    error,
    fetchHistory,
  } = useImports(ACCOUNT_ID);

  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);

  const pageSize = 10;

  const loadHistory = async () => {
    try {
      const result = await fetchHistory(
        page,
        pageSize,
        status || null
      );

      setTotalPages(result.total_pages || 1);
      setTotal(result.total || 0);
    } catch (err) {
      console.error("Failed to load import history:", err);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [page, status]);

  const handleStatusChange = (event) => {
    setStatus(event.target.value);
    setPage(1);
  };

  const handleView = (batch) => {
    navigate(`/import-history/${batch.id}`);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
            <History size={23} />
          </div>

          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Import History
            </h1>
            <p className="mt-1 text-sm text-gray-500">
              Track your previous purchase order imports.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={loadHistory}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Error */}
      {error && (
        <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
          {typeof error === "string" ? error : JSON.stringify(error)}
        </div>
      )}

      {/* Filters */}
      <div className="flex flex-col justify-between gap-3 rounded-xl border border-gray-200 bg-white p-4 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium text-gray-800">
            All Import Batches
          </p>
          <p className="mt-1 text-xs text-gray-500">
            {total} total records
          </p>
        </div>

        <select
          value={status}
          onChange={handleStatusChange}
          className="rounded-lg border border-gray-200 bg-white px-4 py-2.5 text-sm outline-none focus:border-blue-500"
        >
          <option value="">All Statuses</option>
          <option value="completed">Completed</option>
          <option value="partial_success">Partial Success</option>
          <option value="failed">Failed</option>
          <option value="processing">Processing</option>
        </select>
      </div>

      {/* Table */}
      <ImportHistoryTable
        history={history}
        loading={loading}
        onView={handleView}
      />

      {/* Pagination */}
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <p className="text-sm text-gray-500">
          Page {page} of {totalPages}
        </p>

        <div className="flex gap-2">
          <button
            type="button"
            disabled={page <= 1 || loading}
            onClick={() => setPage((prev) => prev - 1)}
            className="rounded-lg border border-gray-200 bg-white px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            Previous
          </button>

          <button
            type="button"
            disabled={page >= totalPages || loading}
            onClick={() => setPage((prev) => prev + 1)}
            className="rounded-lg border border-gray-200 bg-white px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
