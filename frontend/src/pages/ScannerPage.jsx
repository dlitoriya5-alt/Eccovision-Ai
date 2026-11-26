import { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  Award,
  CheckCircle2,
  FileImage,
  Loader2,
  ScanLine,
  Sparkles,
  Trash2,
  UploadCloud,
} from "lucide-react";
import { resolveImageUrl } from "../api/client";
import { analyzeWasteImage } from "../api/ecovisionApi";
import DisposalGuideCard from "../components/DisposalGuideCard";
import { ErrorBanner } from "../components/FeedbackStates";
import { formatConfidence, formatDateTime } from "../utils/formatters";

const ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"];
const ALLOWED_MIME_TYPES = new Set([
  "image/jpeg",
  "image/jpg",
  "image/png",
  "image/webp",
]);
const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024;

export default function ScannerPage() {
  const fileInputRef = useRef(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [dragActive, setDragActive] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const validateFile = (file) => {
    const lowerName = (file.name || "").toLowerCase();
    const hasAllowedExt = ALLOWED_EXTENSIONS.some((ext) =>
      lowerName.endsWith(ext)
    );
    const hasAllowedMime =
      !file.type || ALLOWED_MIME_TYPES.has(file.type.toLowerCase());

    if (!hasAllowedExt || !hasAllowedMime) {
      return "Unsupported file format. Please select a JPG, JPEG, PNG, or WEBP image.";
    }
    if (file.size === 0) {
      return "The selected file is empty.";
    }
    if (file.size > MAX_FILE_SIZE_BYTES) {
      return "Image exceeds the 5 MB maximum upload limit.";
    }
    return null;
  };

  const handleFileSelected = (file) => {
    if (!file) return;
    setError(null);
    setResult(null);

    const validationMessage = validateFile(file);
    if (validationMessage) {
      setSelectedFile(null);
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      setPreviewUrl("");
      setError({ message: validationMessage });
      return;
    }

    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleClear = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(null);
    setPreviewUrl("");
    setResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setDragActive(false);
    const file = event.dataTransfer?.files?.[0];
    if (file) handleFileSelected(file);
  };

  const handleAnalyze = async () => {
    if (!selectedFile || scanning) return;
    setScanning(true);
    setError(null);
    try {
      const data = await analyzeWasteImage(selectedFile);
      setResult(data);
    } catch (err) {
      setError(err);
    } finally {
      setScanning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">
          AI Waste Scanner
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Upload an image of a waste item to classify it with the pretrained ViT
          model, receive a Smart Disposal Guide, and earn EcoPoints.
        </p>
      </div>

      {error && (
        <ErrorBanner
          title="Scan could not be completed"
          message={error.message}
        />
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-4 lg:col-span-5">
          <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
            <input
              ref={fileInputRef}
              type="file"
              accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
              onChange={(e) => handleFileSelected(e.target.files?.[0])}
              className="hidden"
            />

            {!previewUrl ? (
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragActive(true);
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    fileInputRef.current?.click();
                  }
                }}
                className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-12 text-center transition ${
                  dragActive
                    ? "border-emerald-500 bg-emerald-50/70"
                    : "border-[#CFE0D6] bg-[#F9FBFA] hover:border-emerald-500 hover:bg-emerald-50/40"
                }`}
              >
                <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-100 text-emerald-700">
                  <UploadCloud className="h-7 w-7" />
                </div>
                <p className="mt-4 text-base font-bold text-slate-900">
                  Drag & drop waste image here
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Supports JPG, JPEG, PNG, WEBP up to 5 MB
                </p>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    fileInputRef.current?.click();
                  }}
                  className="mt-5 inline-flex items-center gap-2 rounded-xl bg-forest-800 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-forest-700"
                >
                  <FileImage className="h-4 w-4" />
                  Browse Image
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="relative overflow-hidden rounded-2xl border border-slate-200 bg-slate-950/5">
                  <img
                    src={previewUrl}
                    alt="Selected waste preview"
                    className="max-h-80 w-full object-contain bg-slate-900/5"
                  />

                  {scanning && (
                    <div className="absolute inset-0 flex flex-col items-center justify-center bg-forest-950/55 backdrop-blur-[2px]">
                      <div className="scan-beam absolute inset-x-4 h-1 rounded-full bg-gradient-to-r from-transparent via-emerald-400 to-transparent shadow-[0_0_18px_rgba(52,211,153,0.95)]" />
                      <div className="relative z-10 flex items-center gap-2.5 rounded-full bg-forest-900/90 px-4 py-2 text-sm font-semibold text-white ring-1 ring-emerald-400/40">
                        <Loader2 className="h-4 w-4 animate-spin text-emerald-400" />
                        Analyzing waste item...
                      </div>
                    </div>
                  )}
                </div>

                <div className="flex items-center justify-between text-xs text-slate-500">
                  <span className="truncate font-medium text-slate-700">
                    {selectedFile?.name}
                  </span>
                  <span className="ml-2 shrink-0 font-mono">
                    {selectedFile
                      ? `${(selectedFile.size / 1024).toFixed(0)} KB`
                      : ""}
                  </span>
                </div>

                <div className="flex flex-wrap gap-2.5">
                  <button
                    type="button"
                    disabled={scanning}
                    onClick={handleAnalyze}
                    className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-emerald-600 px-4 py-3 text-sm font-bold text-white shadow-sm transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {scanning ? (
                      <>
                        <Loader2 className="h-4 w-4 animate-spin" />
                        Scanning...
                      </>
                    ) : (
                      <>
                        <ScanLine className="h-4 w-4" />
                        Analyze Waste
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    disabled={scanning}
                    onClick={handleClear}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                  >
                    <Trash2 className="h-4 w-4" />
                    Clear
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="space-y-5 lg:col-span-7">
          {!result ? (
            <div className="flex h-full min-h-[320px] flex-col items-center justify-center rounded-2xl border border-dashed border-[#D3E0D8] bg-white p-8 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700">
                <Sparkles className="h-7 w-7" />
              </div>
              <h2 className="mt-4 text-lg font-bold text-slate-900">
                Ready for Classification
              </h2>
              <p className="mt-1.5 max-w-md text-sm text-slate-500">
                Select or drop a clear photo of a single waste item. EcoVision
                AI identifies 12 household waste categories and returns tailored
                disposal instructions.
              </p>
            </div>
          ) : (
            <>
              {!result.is_confident && (
                <div className="flex items-start gap-3 rounded-2xl border border-amber-300 bg-amber-50 p-4 text-amber-950">
                  <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
                  <div>
                    <p className="text-sm font-bold">
                      Uncertain Classification Warning
                    </p>
                    <p className="mt-0.5 text-sm text-amber-900">
                      {result.confidence_message}
                    </p>
                  </div>
                </div>
              )}

              <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
                <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
                  <img
                    src={resolveImageUrl(result.image_url)}
                    alt={result.predicted_category}
                    className="h-28 w-28 shrink-0 rounded-2xl border border-slate-200 object-cover bg-slate-100"
                  />

                  <div className="min-w-0 flex-1 space-y-3">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                          Predicted Category
                        </p>
                        <h2 className="mt-0.5 text-xl font-extrabold text-slate-900">
                          {result.predicted_category}
                        </h2>
                      </div>

                      {typeof result.points_awarded === "number" &&
                        result.points_awarded > 0 && (
                          <div className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-800">
                            <Award className="h-3.5 w-3.5 text-emerald-600" />+
                            {result.points_awarded} EcoPoints
                            {typeof result.total_eco_points === "number" && (
                              <span className="font-medium text-emerald-700">
                                ({result.total_eco_points} total)
                              </span>
                            )}
                          </div>
                        )}
                    </div>

                    <div>
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-600">
                          Model Confidence
                        </span>
                        <span className="font-mono font-bold text-slate-900">
                          {formatConfidence(result.confidence)}
                        </span>
                      </div>
                      <div className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                        <div
                          className={`h-full rounded-full transition-all duration-500 ${
                            result.is_confident
                              ? "bg-emerald-500"
                              : "bg-amber-500"
                          }`}
                          style={{
                            width: `${Math.min(
                              100,
                              Math.max(4, result.confidence * 100)
                            )}%`,
                          }}
                        />
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500">
                      <span className="inline-flex items-center gap-1 font-medium text-slate-700">
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
                        Analysis #{result.analysis_id}
                      </span>
                      <span>•</span>
                      <span>{formatDateTime(result.created_at)}</span>
                    </div>
                  </div>
                </div>

                <div className="mt-5 flex justify-end border-t border-slate-100 pt-4">
                  <button
                    type="button"
                    onClick={handleClear}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-xs font-semibold text-white transition hover:bg-slate-800"
                  >
                    <UploadCloud className="h-3.5 w-3.5" />
                    Scan Another Item
                  </button>
                </div>
              </div>

              <DisposalGuideCard
                guide={result.disposal_guide}
                isConfident={result.is_confident}
              />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
