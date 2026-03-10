"use client";

export default function LoadingState() {
  return (
    <div className="flex flex-col items-center justify-center py-12">
      <div className="relative">
        <div className="w-12 h-12 border-4 border-indigo-200 rounded-full animate-spin border-t-indigo-600" />
      </div>
      <p className="mt-4 text-gray-600 font-medium">
        Enhancing your message...
      </p>
      <p className="mt-1 text-sm text-gray-400">
        Generating both tone variants
      </p>
    </div>
  );
}
