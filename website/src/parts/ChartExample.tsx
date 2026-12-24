import { barY, defineChart } from "@tanstack/charts"
import { Chart } from "@tanstack/charts/react"
import { scaleBand } from "@tanstack/charts/scales/band"
import { scaleLinear } from "@tanstack/charts/scales/linear"
import { tooltip } from "@tanstack/charts/tooltip"

const visitors = [
  { day: "Mon", people: 12 },
  { day: "Tue", people: 18 },
  { day: "Wed", people: 9 },
  { day: "Thu", people: 21 },
  { day: "Fri", people: 34 },
]

const chart = defineChart({
  marks: [barY(visitors, { x: "day", y: "people", fill: "var(--chart-1)" })],
  scales: {
    x: { scale: () => scaleBand().padding(0.2) },
    y: { scale: scaleLinear, nice: true, grid: true, axis: { label: "People" } },
  },
  tooltip,
})

export default function ChartExample() {
  return (
    <figure className="flex flex-col gap-3">
      <Chart definition={chart} height={300} ariaLabel="Visitors each day, Monday to Friday" />
      <figcaption className="text-muted-foreground">
        Friday is the busiest day, with 34 visitors. Wednesday is the quietest, with 9.
      </figcaption>
    </figure>
  )
}
