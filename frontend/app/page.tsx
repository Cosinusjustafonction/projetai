export default function Home() {
  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-bold text-gray-700">Learning Path</h1>
      <div className="flex flex-col items-center justify-center gap-8 py-8">
        {/* Placeholder for Learning Path Nodes */}
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="flex flex-col items-center gap-2">
            <div className={`flex h-16 w-16 items-center justify-center rounded-full border-b-4 text-2xl font-bold shadow-sm transition-transform active:translate-y-[2px] active:border-b-0 ${i === 1 ? "bg-yellow-400 border-yellow-600 text-white" : "bg-gray-200 border-gray-300 text-gray-400"
              }`}>
              {i === 1 ? "★" : "🔒"}
            </div>
            <span className="text-sm font-bold text-gray-400 uppercase">Unit {i}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
