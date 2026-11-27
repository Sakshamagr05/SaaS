
import { useState } from "react";

import {
  generateUploadUrl,
  uploadFileToS3,
  completeUpload,
  getFileSheets,
  parseUploadedFile,
  suggestColumnMapping,
  validateColumnMapping,
  previewPurchaseOrders,
  importPurchaseOrders,
  getImportHistory,
  getImportBatchDetail,
  getImportBatchErrors,
} from "../api/importApi";

export function useImports(accountId) {
  const [file, setFile] = useState(null);
  const [fileId, setFileId] = useState(null);

  const [sheets, setSheets] = useState([]);
  const [selectedSheet, setSelectedSheet] = useState("");

  const [parsedData, setParsedData] = useState(null);
  const [mapping, setMapping] = useState({});
  const [mappingSuggestion, setMappingSuggestion] = useState(null);

  const [preview, setPreview] = useState(null);
  const [importResult, setImportResult] = useState(null);

  const [history, setHistory] = useState([]);
  const [batchDetail, setBatchDetail] = useState(null);
  const [batchErrors, setBatchErrors] = useState([]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const getErrorMessage = (err, fallback) =>
    err.response?.data?.detail?.message ||
    err.response?.data?.detail ||
    err.message ||
    fallback;

  // 1. Select file locally
  const selectFile = (selectedFile) => {
    setFile(selectedFile);
    setFileId(null);
    setSheets([]);
    setSelectedSheet("");
    setParsedData(null);
    setMapping({});
    setMappingSuggestion(null);
    setPreview(null);
    setImportResult(null);
    setError("");
  };

  // 2. Upload file to S3
  const uploadSelectedFile = async (selectedFile = file) => {
    if (!selectedFile) {
        setError("Please select a file first.");
        return;
    }

    try {
      setLoading(true);
      setError("");

      const uploadData = await generateUploadUrl(accountId, selectedFile);

      await uploadFileToS3(uploadData.upload_url, selectedFile);

      await completeUpload(accountId, uploadData.file_id);

      setFileId(uploadData.file_id);

      const sheetData = await getFileSheets(
        accountId,
        uploadData.file_id
      );

      const availableSheets =
        Array.isArray(sheetData) ? sheetData : sheetData.sheets || [];

      setSheets(availableSheets);

      if (availableSheets.length === 0) {
        setSelectedSheet("");
      } else {
        setSelectedSheet(availableSheets[0]);
      }

      return uploadData.file_id;
    } catch (err) {
      setError(getErrorMessage(err, "File upload failed."));
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // 3. Parse selected sheet
  const parseFile = async (sheetName = selectedSheet) => {
    if (!fileId) {
      setError("Upload the file first.");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const data = await parseUploadedFile(
        accountId,
        fileId,
        sheetName || null
      );

      setParsedData(data);
      setPreview(null);
      setImportResult(null);

      return data;
    } catch (err) {
      setError(getErrorMessage(err, "Failed to parse file."));
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // 4. Suggest automatic column mapping
    const suggestMapping = async (columns = parsedData?.columns) => {
        if (!columns) {
            setError("Parse the file first.");
            return;
        }

        try {
            setLoading(true);
            setError("");

            const result = await suggestColumnMapping(accountId, columns);

            setMappingSuggestion(result);
            setMapping(result.suggested_mapping || {});

            return result;
        } catch (err) {
            setError(getErrorMessage(err, "Failed to suggest column mapping."));
            throw err;
        } finally {
            setLoading(false);
        }
    };

  // 5. Update manual mapping
  const updateMapping = (sourceColumn, targetField) => {
    setMapping((prev) => {
      const updated = { ...prev };

      // Remove empty or previous assignment for this source column
      delete updated[sourceColumn];

      // Prevent assigning one target to multiple source columns
      if (targetField) {
        Object.keys(updated).forEach((column) => {
          if (updated[column] === targetField) {
            delete updated[column];
          }
        });

        updated[sourceColumn] = targetField;
      }

      return updated;
    });

    setPreview(null);
  };

  // 6. Validate manual mapping
    const validateMapping = async (mappingToValidate = mapping) => {
        if (!parsedData) {
            setError("Parse the file first.");
            return;
        }

        try {
            setLoading(true);
            setError("");

            const result = await validateColumnMapping(
            accountId,
            parsedData.columns,
            mappingToValidate
            );

            setMapping(mappingToValidate);

            return result;
        } catch (err) {
            setError(getErrorMessage(err, "Column mapping validation failed."));
            throw err;
        } finally {
            setLoading(false);
        }
    };

  // 7. Generate import preview
    const generatePreview = async (mappingToUse = mapping) => {
        if (!fileId || !parsedData) {
            setError("Upload and parse the file first.");
            return;
        }

        try {
            setLoading(true);
            setError("");

            const result = await previewPurchaseOrders(
                accountId,
                fileId,
                parsedData.columns,
                mappingToUse,
                selectedSheet || null
            );

            setMapping(mappingToUse);
            setPreview(result);

            return result;
        } catch (err) {
            setError(getErrorMessage(err, "Failed to generate import preview."));
            throw err;
        } finally {
            setLoading(false);
        }
    };

  // 8. Confirm and execute import
  const confirmImport = async () => {
    if (!fileId || !preview) {
      setError("Generate the import preview first.");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const result = await importPurchaseOrders(
        accountId,
        fileId,
        parsedData.columns,
        mapping,
        selectedSheet || null
      );

      setImportResult(result);

      return result;
    } catch (err) {
      setError(getErrorMessage(err, "Purchase order import failed."));
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // 9. Fetch import history
  const fetchHistory = async (
    page = 1,
    pageSize = 10,
    status = null
  ) => {
    try {
      setLoading(true);
      setError("");

      const result = await getImportHistory(
        accountId,
        page,
        pageSize,
        status
      );

      setHistory(result.items || []);

      return result;
    } catch (err) {
      setError(getErrorMessage(err, "Failed to fetch import history."));
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // 10. Fetch batch details
  const fetchBatchDetail = async (batchId) => {
    try {
      setLoading(true);
      setError("");

      const result = await getImportBatchDetail(accountId, batchId);

      setBatchDetail(result);

      return result;
    } catch (err) {
      setError(getErrorMessage(err, "Failed to fetch import details."));
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // 11. Fetch batch errors
  const fetchBatchErrors = async (batchId) => {
    try {
      setLoading(true);
      setError("");

      const result = await getImportBatchErrors(accountId, batchId);

      setBatchErrors(result.items || []);

      return result;
    } catch (err) {
      setError(getErrorMessage(err, "Failed to fetch import errors."));
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return {
    file,
    fileId,
    sheets,
    selectedSheet,
    setSelectedSheet,
    parsedData,
    mapping,
    mappingSuggestion,
    preview,
    importResult,
    history,
    batchDetail,
    batchErrors,
    loading,
    error,

    selectFile,
    uploadSelectedFile,
    parseFile,
    suggestMapping,
    updateMapping,
    validateMapping,
    generatePreview,
    confirmImport,
    fetchHistory,
    fetchBatchDetail,
    fetchBatchErrors,
  };
}
