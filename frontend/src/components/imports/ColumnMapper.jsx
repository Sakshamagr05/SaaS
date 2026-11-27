
import { useState } from "react";
import { ArrowRight, CheckCircle2, AlertCircle } from "lucide-react";

const FIELD_OPTIONS = [
  { value: "order_number", label: "Order Number" },
  { value: "supplier", label: "Supplier" },
  { value: "order_date", label: "Order Date" },
  { value: "expected_delivery_date", label: "Expected Delivery Date" },
  { value: "status", label: "Status" },
  { value: "notes", label: "Notes" },
  { value: "material", label: "Material" },
  { value: "ordered_quantity", label: "Ordered Quantity" },
  { value: "unit", label: "Unit" },
  { value: "unit_price", label: "Unit Price" },
];

export default function ColumnMapper({
  columns = [],
  suggestedMapping = {},
  onValidate,
  loading = false,
}) {
  const [mapping, setMapping] = useState(suggestedMapping);

  const handleMappingChange = (column, field) => {
    setMapping((prev) => {
      const updated = { ...prev };

      if (field === "") {
        delete updated[column];
      } else {
        updated[column] = field;
      }

      return updated;
    });
  };

  const handleValidate = () => {
    onValidate(mapping);
  };

  const mappedFields = Object.values(mapping).filter(Boolean);
  const duplicateFields =
    mappedFields.length !== new Set(mappedFields).size;

  const requiredFields = [
    "order_number",
    "supplier",
    "order_date",
    "material",
    "ordered_quantity",
    "unit",
    "unit_price",
  ];

  const missingFields = requiredFields.filter(
    (field) => !mappedFields.includes(field)
  );

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-6 space-y-5">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">
          Map Excel Columns
        </h2>
        <p className="mt-1 text-sm text-gray-500">
          Match your spreadsheet columns with ProcureWise fields.
        </p>
      </div>

      <div className="space-y-3">
        {columns.map((column) => (
          <div
            key={column}
            className="grid grid-cols-[1fr_auto_1fr] items-center gap-3 rounded-lg border border-gray-100 p-3"
          >
            <div className="min-w-0">
              <p className="text-xs text-gray-500">Excel Column</p>
              <p className="truncate text-sm font-medium text-gray-800">
                {column}
              </p>
            </div>

            <ArrowRight size={18} className="text-gray-400" />

            <div>
              <label className="mb-1 block text-xs text-gray-500">
                ProcureWise Field
              </label>

              <select
                value={mapping[column] || ""}
                onChange={(e) =>
                  handleMappingChange(column, e.target.value)
                }
                disabled={loading}
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-blue-500"
              >
                <option value="">Ignore this column</option>

                {FIELD_OPTIONS.map((field) => (
                  <option
                    key={field.value}
                    value={field.value}
                    disabled={
                      mappedFields.includes(field.value) &&
                      mapping[column] !== field.value
                    }
                  >
                    {field.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
        ))}
      </div>

      {duplicateFields && (
        <div className="flex items-center gap-2 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          <AlertCircle size={18} />
          A ProcureWise field cannot be mapped more than once.
        </div>
      )}

      {!duplicateFields && missingFields.length > 0 && (
        <div className="rounded-lg bg-amber-50 p-3 text-sm text-amber-700">
          Missing required fields: {missingFields.join(", ")}
        </div>
      )}

      {!duplicateFields && missingFields.length === 0 && (
        <div className="flex items-center gap-2 rounded-lg bg-green-50 p-3 text-sm text-green-700">
          <CheckCircle2 size={18} />
          All required fields are mapped.
        </div>
      )}

      <button
        type="button"
        onClick={handleValidate}
        disabled={
          loading ||
          duplicateFields ||
          missingFields.length > 0
        }
        className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? "Validating..." : "Validate Mapping"}
      </button>
    </div>
  );
}
