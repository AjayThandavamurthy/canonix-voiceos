import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { Phone } from "lucide-react"

export default function PhonenumbersPage() {
  return (
    <>
      <PageHeader 
        title="Phone Numbers" 
        description="Manage your dedicated phone numbers." 
      />
      <EmptyState
        icon={Phone}
        title="No phone numbers yet"
        description="Get started by creating your first phone numbers."
      />
    </>
  )
}
