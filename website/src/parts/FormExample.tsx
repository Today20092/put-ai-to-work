import { useState } from "react"
import { useForm } from "@tanstack/react-form"

import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"

const required = (problem: string) => ({ value }: { value: string }) =>
  value.trim() ? undefined : { message: problem }

// Checks the answers only. Sending them needs a service: see "When a plain website isn't enough" in AGENTS.md.
export default function FormExample() {
  const [done, setDone] = useState(false)
  const form = useForm({
    defaultValues: { name: "", message: "" },
    onSubmit: () => setDone(true),
  })

  return (
    <form
      noValidate
      onSubmit={(event) => {
        event.preventDefault()
        setDone(false)
        form.handleSubmit()
      }}
    >
      <FieldGroup>
        <form.Field name="name" validators={{ onSubmit: required("Write your name.") }}>
          {(field) => (
            <Field data-invalid={!field.state.meta.isValid}>
              <FieldLabel htmlFor="form-name">Your name</FieldLabel>
              <Input
                id="form-name"
                autoComplete="name"
                value={field.state.value}
                onChange={(event) => field.handleChange(event.target.value)}
                aria-invalid={!field.state.meta.isValid}
                aria-describedby="form-name-error"
              />
              <FieldError id="form-name-error" errors={field.state.meta.errors} />
            </Field>
          )}
        </form.Field>
        <form.Field name="message" validators={{ onSubmit: required("Write a message.") }}>
          {(field) => (
            <Field data-invalid={!field.state.meta.isValid}>
              <FieldLabel htmlFor="form-message">Message</FieldLabel>
              <Textarea
                id="form-message"
                value={field.state.value}
                onChange={(event) => field.handleChange(event.target.value)}
                aria-invalid={!field.state.meta.isValid}
                aria-describedby="form-message-error"
              />
              <FieldError id="form-message-error" errors={field.state.meta.errors} />
            </Field>
          )}
        </form.Field>
        <div className="flex flex-wrap items-center gap-4">
          <Button type="submit" size="lg">
            Send
          </Button>
          <p role="status">{done && "It works. This example doesn't send anything."}</p>
        </div>
      </FieldGroup>
    </form>
  )
}
