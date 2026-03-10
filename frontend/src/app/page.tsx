"use client";

import { useState } from "react";
import MessageInput from "@/components/MessageInput";
import ToneCard from "@/components/ToneCard";
import LoadingState from "@/components/LoadingState";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface RewriteVariant {
  tone: string;
  rewritten_message: string;
  processing_time_ms: number;
}

interface ApiResponse {
  original_message: string;
  rewrites: RewriteVariant[];
  total_processing_time_ms: number;
}

export default function Home() {
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<ApiResponse | null>(null);
  const [selectedTone, setSelectedTone] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleEnhance = async () => {
    setIsLoading(true);
    setError(null);
    setResults(null);
    setSelectedTone(null);

    try {
      const res = await fetch(`${API_BASE}/api/v1/rewrite-both`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          original_message: message,
          tone: "business-casual",
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => null);
        throw new Error(
          errData?.detail || `Request failed with status ${res.status}`
        );
      }

      const data: ApiResponse = await res.json();
      setResults(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to enhance message"
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setMessage("");
    setResults(null);
    setSelectedTone(null);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-2xl mx-auto px-4 py-12">
        <header className="text-center mb-10">
          <h1 className="text-3xl font-bold text-gray-900">
            Message Enhancer
          </h1>
          <p className="mt-2 text-gray-500">
            Transform your casual messages into polished, professional
            conversations
          </p>
        </header>

        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 mb-6">
          <MessageInput
            value={message}
            onChange={setMessage}
            onSubmit={handleEnhance}
            isLoading={isLoading}
          />
        </div>

        {isLoading && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
            <LoadingState />
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 mb-6">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}

        {results && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">
                Choose your tone
              </h2>
              <div className="flex items-center gap-3">
                <span className="text-sm text-gray-400">
                  Total: {results.total_processing_time_ms}ms
                </span>
                <button
                  onClick={handleReset}
                  className="text-sm text-indigo-600 hover:text-indigo-700 font-medium"
                >
                  Start over
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {results.rewrites.map((variant) => (
                <ToneCard
                  key={variant.tone}
                  tone={variant.tone}
                  message={variant.rewritten_message}
                  processingTimeMs={variant.processing_time_ms}
                  isSelected={selectedTone === variant.tone}
                  onSelect={() => setSelectedTone(variant.tone)}
                />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
