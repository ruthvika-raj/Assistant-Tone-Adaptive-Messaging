"use client";

import { useState } from "react";

interface ToneCardProps {
  tone: string;
  message: string;
  processingTimeMs: number;
  isSelected: boolean;
  onSelect: () => void;
}

const toneLabels: Record<string, string> = {
  "business-casual": "Business Casual",
  formal: "Formal",
};


export default function ToneCard({
  tone,
  message,
  processingTimeMs,
  isSelected,
  onSelect,
}: ToneCardProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={`rounded-xl border-2 p-5 transition-all ${
        isSelected
          ? "border-indigo-500 bg-indigo-50 shadow-md"
          : "border-gray-200 bg-white hover:border-gray-300"
      }`}
    >
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="font-semibold text-gray-900">
            {toneLabels[tone] || tone}
          </h3>
        </div>
        {processingTimeMs > 0 && (
          <span className="text-xs text-gray-400">{processingTimeMs}ms</span>
        )}
        {processingTimeMs === 0 && (
          <span className="text-xs text-green-500 font-medium">cached</span>
        )}
      </div>

      <p className="text-gray-800 leading-relaxed mb-4">{message}</p>

      <div className="flex items-center gap-2">
        <button
          onClick={onSelect}
          className={`flex-1 py-2 rounded-lg font-medium text-sm transition-colors ${
            isSelected
              ? "bg-indigo-600 text-white"
              : "bg-gray-100 text-gray-700 hover:bg-gray-200"
          }`}
        >
          {isSelected ? "Selected" : "Use this"}
        </button>
        <button
          onClick={handleCopy}
          className="px-3 py-2 rounded-lg text-sm border border-gray-200 text-gray-600 hover:bg-gray-50 transition-colors"
        >
          {copied ? "Copied!" : "Copy"}
        </button>
      </div>
    </div>
  );
}
