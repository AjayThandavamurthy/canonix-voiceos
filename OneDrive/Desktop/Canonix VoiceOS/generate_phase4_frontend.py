import os

base_dir = "frontend/src/app/(dashboard)"

files = {
    "settings/page.tsx": """import { PageHeader } from "@/components/layout/PageHeader"
import { SectionCard } from "@/components/ui-custom/SectionCard"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"

export default function SettingsPage() {
  return (
    <>
      <PageHeader title="Settings" description="Manage your organization profile and preferences." />
      <div className="space-y-6">
        <SectionCard title="Organization Profile" description="Update your public facing business details.">
          <form className="space-y-4 max-w-2xl">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label>Business Name</Label>
                <Input defaultValue="Acme Corp" />
              </div>
              <div className="space-y-2">
                <Label>Industry</Label>
                <Input defaultValue="Healthcare" />
              </div>
            </div>
            <div className="space-y-2">
              <Label>Description</Label>
              <Textarea placeholder="A brief description of your business" />
            </div>
          </form>
        </SectionCard>
      </div>
    </>
  )
}
""",
    "agents/page.tsx": """import { PageHeader } from "@/components/layout/PageHeader"
import { Button } from "@/components/ui/button"
import { Plus } from "lucide-react"
import Link from "next/link"
import { DataTable } from "@/components/ui-custom/DataTable"

export default function AgentsPage() {
  const data = [
    { id: "1", name: "Front Desk Receptionist", status: "Active", language: "English (US)" }
  ]
  const columns = [
    { key: "name", label: "Agent Name" },
    { key: "language", label: "Language" },
    { key: "status", label: "Status" }
  ]

  return (
    <>
      <PageHeader 
        title="AI Agents" 
        description="Manage your AI voice assistants."
        actions={
          <Button asChild>
            <Link href="/agents/new"><Plus className="mr-2 h-4 w-4" /> Create Agent</Link>
          </Button>
        }
      />
      <DataTable columns={columns} data={data} />
    </>
  )
}
""",
    "agents/new/page.tsx": """import { PageHeader } from "@/components/layout/PageHeader"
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
""",
    "knowledge/page.tsx": """import { PageHeader } from "@/components/layout/PageHeader"
import { Button } from "@/components/ui/button"
import { Upload } from "lucide-react"
import { DataTable } from "@/components/ui-custom/DataTable"

export default function KnowledgePage() {
  const data = [
    { id: "1", name: "Company_FAQ.pdf", type: "PDF", status: "Processed" }
  ]
  const columns = [
    { key: "name", label: "Document Name" },
    { key: "type", label: "Type" },
    { key: "status", label: "Status" }
  ]

  return (
    <>
      <PageHeader 
        title="Knowledge Base" 
        description="Upload documents to train your AI agents."
        actions={
          <Button>
            <Upload className="mr-2 h-4 w-4" /> Upload File
          </Button>
        }
      />
      <DataTable columns={columns} data={data} />
    </>
  )
}
"""
}

for name, content in files.items():
    dir_path = os.path.dirname(os.path.join(base_dir, name))
    os.makedirs(dir_path, exist_ok=True)
    with open(os.path.join(base_dir, name), "w") as f:
        f.write(content)

print("Phase 4 Frontend UI generated.")
