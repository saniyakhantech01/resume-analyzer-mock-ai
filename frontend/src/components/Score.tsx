export function Meter({ name, value }: { name: string; value: number | null }) {
  return (
    <div className="my-4">
      <div className="flex justify-between gap-2 text-sm font-medium mb-2">
        {name}
        <strong>{value === null ? "N/A" : Math.round(value) + "%"}</strong>
      </div>
      <div className="h-2 rounded-full bg-[var(--line)]">
        <div
          style={{ width: (value || 0) + "%" }}
          className="h-full rounded-full bg-indigo-500"
        />
      </div>
    </div>
  );
}
import { lazy, Suspense } from "react";
const Chart = lazy(() => import("./Chart"));
export function Ring({ value }: { value: number }) {
  return (
    <Suspense fallback={<div className="size-[132px] animate-pulse" />}>
      <Chart value={value} />
    </Suspense>
  );
}
