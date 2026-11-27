
import { useRef, useState } from "react";
import { Upload, FileSpreadsheet, X } from "lucide-react";

export default function FileUploader({
  onUpload,
  loading = false,
}) {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);

  const validateFile = (selectedFile) => {
    if (!selectedFile) return false;

    const extension = selectedFile.name
      .split(".")
      .pop()
      .toLowerCase();

    if (!["xlsx", "csv"].includes(extension)) {
      setError("Only Excel (.xlsx) and CSV files are supported.");
      return false;
    }

    if (selectedFile.size > 20 * 1024 * 1024) {
      setError("File size must not exceed 20 MB.");
      return false;
    }

    setError("");
    setFile(selectedFile);
    return true;
  };

  const handleFileChange = (event) => {
    validateFile(event.target.files?.[0]);
    event.target.value = "";
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);
    validateFile(event.dataTransfer.files?.[0]);
  };

  const handleUpload = async () => {
    if (!file) return;

    try {
      await onUpload(file);
      setFile(null);
    } catch {
      // Parent component handles the error.
    }
  };

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-6 space-y-5">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">
          Upload Purchase Orders
        </h2>
        <p className="mt-1 text-sm text-gray-500">
          Upload an Excel or CSV file to import purchase orders.
        </p>
      </div>

      <div
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        onClick={() => !loading && inputRef.current?.click()}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-10 text-center transition ${
          dragging
            ? "border-blue-500 bg-blue-50"
            : "border-gray-300 hover:border-blue-400 hover:bg-gray-50"
        }`}
      >
        <Upload size={32} className="mb-3 text-blue-600" />

        <p className="text-sm font-medium text-gray-700">
          Drag and drop your file here
        </p>

        <p className="mt-1 text-sm text-gray-500">
          or click to browse
        </p>

        <p className="mt-3 text-xs text-gray-400">
          Supported formats: XLSX, CSV · Maximum size: 20 MB
        </p>

        <input
          ref={inputRef}
          type="file"
          accept=".xlsx,.csv"
          hidden
          disabled={loading}
          onChange={handleFileChange}
        />
      </div>

      {error && (
        <p className="text-sm text-red-600">{error}</p>
      )}

      {file && (
        <div className="flex items-center justify-between rounded-lg border border-gray-200 p-3">
          <div className="flex items-center gap-3 min-w-0">
            <FileSpreadsheet className="shrink-0 text-green-600" size={22} />

            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-gray-800">
                {file.name}
              </p>
              <p className="text-xs text-gray-500">
                {(file.size / (1024 * 1024)).toFixed(2)} MB
              </p>
            </div>
          </div>

          <button
            type="button"
            disabled={loading}
            onClick={() => setFile(null)}
            className="rounded-lg p-2 text-gray-500 hover:bg-gray-100"
          >
            <X size={18} />
          </button>
        </div>
      )}

      <button
        type="button"
        onClick={handleUpload}
        disabled={!file || loading}
        className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        <Upload size={17} />
        {loading ? "Uploading..." : "Upload File"}
      </button>
    </div>
  );
}
