export function Logo({ compact = false }: { compact?: boolean }) {
  return (
    <div className="flex items-center gap-2.5">
      <img
        src="/favicon.png"
        alt="AlgoSys Logo"
        className="h-8 w-8 shrink-0 object-contain transition-transform duration-300 hover:scale-110"
      />

      {!compact && (
        <span className="text-xl font-bold tracking-tight whitespace-nowrap">
          Algosys
          <span className="text-cyan"> AI</span>
        </span>
      )}
    </div>
  );
}