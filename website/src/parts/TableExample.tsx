import {
  createSortedRowModel,
  rowSortingFeature,
  sortFn_text,
  tableFeatures,
  useTable,
  type ColumnDef,
} from "@tanstack/react-table"
import { ArrowDown, ArrowUp, ArrowUpDown } from "lucide-react"

import { Button } from "@/components/ui/button"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"

const features = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
  sortFns: { text: sortFn_text },
})

const data = [
  { name: "Bread", price: 4 },
  { name: "Cake", price: 18 },
  { name: "Cookies", price: 6 },
]

const columns: ColumnDef<typeof features, (typeof data)[number]>[] = [
  { accessorKey: "name", header: "Name" },
  { accessorKey: "price", header: "Price", cell: (cell) => `$${cell.getValue<number>()}` },
]

const icons = { asc: ArrowUp, desc: ArrowDown, none: ArrowUpDown }

export default function TableExample() {
  const table = useTable({ features, columns, data })

  return (
    <Table>
      <TableHeader>
        {table.getHeaderGroups().map((group) => (
          <TableRow key={group.id}>
            {group.headers.map((header) => {
              const sorted = header.column.getIsSorted()
              const Icon = icons[sorted || "none"]
              return (
                <TableHead
                  key={header.id}
                  aria-sort={sorted ? (sorted === "asc" ? "ascending" : "descending") : "none"}
                >
                  <Button variant="ghost" onClick={header.column.getToggleSortingHandler()}>
                    <table.FlexRender header={header} />
                    <Icon data-icon="inline-end" />
                  </Button>
                </TableHead>
              )
            })}
          </TableRow>
        ))}
      </TableHeader>
      <TableBody>
        {table.getRowModel().rows.map((row) => (
          <TableRow key={row.id}>
            {row.getAllCells().map((cell) => (
              <TableCell key={cell.id} className="px-4">
                <table.FlexRender cell={cell} />
              </TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}
