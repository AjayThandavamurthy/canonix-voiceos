import { PageHeader } from "@/components/layout/PageHeader"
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
