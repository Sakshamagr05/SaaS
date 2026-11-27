
import api from "./axios";

// 1. Generate presigned upload URL
export const generateUploadUrl = async (accountId, file) => {
  const response = await api.post(
    `/accounts/${accountId}/files/upload-url`,
    {
      filename: file.name,
      content_type: file.type,
    }
  );

  return response.data;
};

// 2. Upload file directly to S3
export const uploadFileToS3 = async (uploadUrl, file) => {
  const response = await fetch(uploadUrl, {
    method: "PUT",
    headers: {
      "Content-Type": file.type,
    },
    body: file,
  });

  if (!response.ok) {
    throw new Error("File upload to S3 failed.");
  }

  return true;
};

// 3. Complete upload
export const completeUpload = async (accountId, fileId) => {
  const response = await api.post(
    `/accounts/${accountId}/files/${fileId}/complete`
  );

  return response.data;
};

// 4. Get Excel sheet names
export const getFileSheets = async (accountId, fileId) => {
  const response = await api.get(
    `/accounts/${accountId}/files/${fileId}/sheets`
  );

  return response.data;
};

// 5. Parse uploaded file
export const parseUploadedFile = async (
  accountId,
  fileId,
  sheetName = null
) => {
  const response = await api.post(
    `/accounts/${accountId}/files/${fileId}/parse`,
    null,
    {
      params: sheetName ? { sheet_name: sheetName } : {},
    }
  );

  return response.data;
};

// 6. Suggest column mapping
export const suggestColumnMapping = async (accountId, columns) => {
  const response = await api.post(
    `/accounts/${accountId}/imports/purchase-orders/mapping/suggest`,
    { columns }
  );

  return response.data;
};

// 7. Validate manual column mapping
export const validateColumnMapping = async (
  accountId,
  columns,
  mapping
) => {
  const response = await api.post(
    `/accounts/${accountId}/imports/purchase-orders/mapping/validate`,
    { columns, mapping }
  );

  return response.data;
};

// 8. Generate import preview
export const previewPurchaseOrders = async (
  accountId,
  fileId,
  columns,
  mapping,
  sheetName = null
) => {
  const response = await api.post(
    `/accounts/${accountId}/files/${fileId}/purchase-orders/preview`,
    { columns, mapping },
    {
      params: sheetName ? { sheet_name: sheetName } : {},
    }
  );

  return response.data;
};

// 9. Import purchase orders
export const importPurchaseOrders = async (
  accountId,
  fileId,
  columns,
  mapping,
  sheetName = null
) => {
  const response = await api.post(
    `/accounts/${accountId}/files/${fileId}/purchase-orders/import`,
    { columns, mapping },
    {
      params: sheetName ? { sheet_name: sheetName } : {},
    }
  );

  return response.data;
};

// 10. Get import history
export const getImportHistory = async (
  accountId,
  page = 1,
  pageSize = 10,
  status = null
) => {
  const response = await api.get(
    `/accounts/${accountId}/imports/`,
    {
      params: {
        page,
        page_size: pageSize,
        ...(status ? { status } : {}),
      },
    }
  );

  return response.data;
};

// 11. Get import batch details
export const getImportBatchDetail = async (accountId, batchId) => {
  const response = await api.get(
    `/accounts/${accountId}/imports/${batchId}`
  );

  return response.data;
};

// 12. Get import batch errors
export const getImportBatchErrors = async (accountId, batchId) => {
  const response = await api.get(
    `/accounts/${accountId}/imports/${batchId}/errors`
  );

  return response.data;
};
