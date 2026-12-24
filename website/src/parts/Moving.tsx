import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { toast, Toaster } from "@/components/ui/toast"

export function QuestionList() {
  return (
    <Accordion>
      <AccordionItem value="where">
        <AccordionTrigger>Where do I park?</AccordionTrigger>
        <AccordionContent>Behind the building.</AccordionContent>
      </AccordionItem>
      <AccordionItem value="children">
        <AccordionTrigger>Can I bring my children?</AccordionTrigger>
        <AccordionContent>Yes.</AccordionContent>
      </AccordionItem>
    </Accordion>
  )
}

export function TabsExample() {
  return (
    <Tabs defaultValue="week">
      <TabsList>
        <TabsTrigger value="week">Weekdays</TabsTrigger>
        <TabsTrigger value="weekend">Weekend</TabsTrigger>
      </TabsList>
      <TabsContent value="week">Open 9 to 5.</TabsContent>
      <TabsContent value="weekend">Open 10 to 2.</TabsContent>
    </Tabs>
  )
}

export function Popups() {
  return (
    <div className="flex flex-wrap gap-3">
      <Dialog>
        <DialogTrigger render={<Button size="lg" variant="outline" />}>Open a window</DialogTrigger>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>A window</DialogTitle>
            <DialogDescription>For one short task. Escape closes it.</DialogDescription>
          </DialogHeader>
        </DialogContent>
      </Dialog>
      <Sheet>
        <SheetTrigger render={<Button size="lg" variant="outline" />}>Open a side panel</SheetTrigger>
        <SheetContent>
          <SheetHeader>
            <SheetTitle>A side panel</SheetTitle>
            <SheetDescription>For a menu on a phone.</SheetDescription>
          </SheetHeader>
        </SheetContent>
      </Sheet>
      <Button size="lg" variant="outline" onClick={() => toast("Saved")}>
        Show a message
      </Button>
      <Toaster />
    </div>
  )
}
