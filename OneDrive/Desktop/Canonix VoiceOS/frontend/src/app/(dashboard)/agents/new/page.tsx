import { PageHeader } from "@/components/layout/PageHeader"
import { SectionCard } from "@/components/ui-custom/SectionCard"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"

export default function NewAgentPage() {
  return (
    <>
      <PageHeader title="Create AI Agent" description="Design a new voice assistant persona." />
      <div className="space-y-6 max-w-3xl">
        <SectionCard title="Basic Information">
          <form className="space-y-4">
            <div className="space-y-2">
              <Label>Agent Name</Label>
              <Input placeholder="e.g. Sales Assistant" />
            </div>
            <div className="space-y-2">
              <Label>Greeting Message</Label>
              <Textarea placeholder="Hi, this is Acme Corp. How can I help you today?" />
            </div>
          </form>
        </SectionCard>
        
        <SectionCard title="System Prompt Builder">
          <form className="space-y-4">
            <div className="space-y-2">
              <Label>Identity & Role</Label>
              <Textarea className="h-32" placeholder="You are a helpful receptionist at a dental clinic..." />
            </div>
            <div className="space-y-2">
              <Label>Rules & Guidelines</Label>
              <Textarea className="h-32" placeholder="1. Always be polite. 2. Never offer medical advice..." />
            </div>
          </form>
        </SectionCard>
        <div className="flex justify-end gap-2">
          <Button variant="outline">Cancel</Button>
          <Button>Save Agent</Button>
        </div>
      </div>
    </>
  )
}
