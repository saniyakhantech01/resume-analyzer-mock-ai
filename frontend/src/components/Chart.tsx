import { PieChart, Pie } from "recharts";
export default function Ring({ value }: { value: number }) {
  return (
    <div className="relative size-[132px] shrink-0" inert>
      <PieChart accessibilityLayer={false} width={132} height={132}>
        <Pie
          data={[
            { v: value, fill: "#6055ed" },
            { v: 100 - value, fill: "var(--line)" },
          ]}
          dataKey="v"
          stroke="none"
          startAngle={90}
          endAngle={-270}
          innerRadius={51}
          outerRadius={63}
          isAnimationActive={false}
        />
      </PieChart>
      <strong className="absolute inset-0 grid place-items-center text-2xl tracking-tight">
        {value}%
      </strong>
    </div>
  );
}
