
import { useNavigate } from "react-router-dom";
import { FileSpreadsheet, AlertCircle } from "lucide-react";

import { useImports } from "../hooks/useImports";
import { ACCOUNT_ID } from "../config";

import FileUploader from "../components/imports/FileUploader";
import SheetSelector from "../components/imports/SheetSelector";
import ColumnMapper from "../components/imports/ColumnMapper";
import ImportPreview from "../components/imports/ImportPreview";
import ImportResult from "../components/imports/ImportResult";

export default function ImportPurchaseOrders() {
  const navigate = useNavigate();

  const {
    fileId,
    sheets,
    selectedSheet,
    setSelectedSheet,
    parsedData,
    mapping,
    mappingSuggestion,
    preview,
    importResult,
    loading,
    error,
    selectFile,
    uploadSelectedFile,
    parseFile,
    suggestMapping,
    validateMapping,
    generatePreview,
    confirmImport,
  } = useImports(ACCOUNT_ID);

  const handleUpload = async (file) => {
    selectFile(file);
    await uploadSelectedFile(file);
  };

    const handleParse = async () => {
        const data = await parseFile(selectedSheet);
        await suggestMapping(data.columns);
    };

  const handleValidate = async (newMapping) => {
    try {
        await validateMapping(newMapping);
        await generatePreview(newMapping);
    } catch (err) {
        console.error("Mapping validation failed:", err);
    }
  };

  const handleImportAgain = () => {
    selectFile(null);
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
          <FileSpreadsheet size={23} />
        </div>

        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Import Purchase Orders
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Upload and import purchase orders from Excel or CSV files.
          </p>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="flex items-start gap-2 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle size={18} className="mt-0.5 shrink-0" />
          <p>{typeof error === "string" ? error : JSON.stringify(error)}</p>
        </div>
      )}

      {/* Step 1: Upload */}
      {!importResult && (
        <FileUploader
          onUpload={handleUpload}
          loading={loading}
        />
      )}

      {/* Step 2: Select Worksheet */}
      {fileId && sheets.length > 0 && !parsedData && !importResult && (
        <SheetSelector
          sheets={sheets}
          selectedSheet={selectedSheet}
          onChange={setSelectedSheet}
          onContinue={handleParse}
          loading={loading}
        />
      )}

      {/* Step 3: Column Mapping */}
      {parsedData && !preview && !importResult && (
        <ColumnMapper
          columns={parsedData.columns || []}
          suggestedMapping={mappingSuggestion?.suggested_mapping || mapping}
          onValidate={handleValidate}
          loading={loading}
        />
      )}

      {/* Step 4: Preview */}
      {preview && !importResult && (
        <ImportPreview
          preview={preview}
          onImport={confirmImport}
          loading={loading}
        />
      )}

      {/* Step 5: Result */}
      {importResult && (
        <ImportResult
          result={importResult}
          onImportAgain={handleImportAgain}
          onViewHistory={() => navigate("/import-history")}
        />
      )}
    </div>
  );
}
