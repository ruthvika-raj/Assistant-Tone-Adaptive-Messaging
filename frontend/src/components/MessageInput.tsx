"use client";

interface MessageInputProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  isLoading: boolean;
}

export default function MessageInput({
  value,
  onChange,
  onSubmit,
  isLoading,
}: MessageInputProps) {
  const charCount = value.length;
  const isValid = charCount >= 5 && charCount <= 1000;
  const isTooShort = charCount > 0 && charCount < 5;

  return (
    <div className="w-full">
      <label
        htmlFor="message"
        className="block text-sm font-medium text-gray-700 mb-2"
      >
        Your message
      </label>
      <textarea
        id="message"
        rows={4}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Type your message here... e.g. Hey! Saw your profile, wanna grab coffee?"
        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 resize-none text-gray-900 placeholder-gray-400"
        disabled={isLoading}
      />
      <div className="flex items-center justify-between mt-2">
        <span
          className={`text-sm ${
            isTooShort
              ? "text-red-500"
              : charCount > 900
              ? "text-amber-500"
              : "text-gray-400"
          }`}
        >
          {charCount}/1000
          {isTooShort && " (minimum 5 characters)"}
        </span>
        <button
          onClick={onSubmit}
          disabled={!isValid || isLoading}
          className="px-6 py-2.5 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? "Enhancing..." : "Enhance Message"}
        </button>
      </div>
    </div>
  );
}
