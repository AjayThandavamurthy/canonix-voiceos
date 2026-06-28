import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { CreditCard } from "lucide-react"

export default function BillingPage() {
  return (
    <>
      <PageHeader 
        title="Billing & Subscriptions" 
        description="Manage your plan and view usage." 
      />
      <EmptyState
        icon={CreditCard}
        title="No billing & subscriptions yet"
        description="Get started by creating your first billing & subscriptions."
      />
    </>
  )
}
