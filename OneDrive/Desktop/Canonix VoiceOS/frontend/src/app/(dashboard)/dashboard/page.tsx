"use client"

import { useEffect, useState } from "react"
import { PageHeader } from "@/components/layout/PageHeader"
import { EmptyState } from "@/components/layout/EmptyState"
import { LayoutDashboard } from "lucide-react"
import { useRouter } from "next/navigation"
import { getSupabaseBrowserClient } from "@/lib/supabase/client"

export default function DashboardPage() {
  const router = useRouter()
  const [orgName, setOrgName] = useState("Dashboard")
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function loadDashboard() {
      try {
        const supabase = getSupabaseBrowserClient()
        const { data: { session } } = await supabase.auth.getSession()

        if (!session) {
          router.push("/login")
          return
        }

        const response = await fetch("http://localhost:8000/api/v1/organizations/me", {
          headers: {
            "Authorization": `Bearer ${session.access_token}`
          }
        })

        if (response.ok) {
          const orgs = await response.json()
          if (Array.isArray(orgs) && orgs.length > 0) {
            setOrgName(orgs[0].name)
          } else {
            router.push("/setup")
          }
        } else {
          console.error("Failed to fetch organizations")
        }
      } catch (err) {
        console.error("Dashboard error:", err)
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [router])

  if (loading) {
    return (
      <div className="flex h-[50vh] items-center justify-center">
        <div className="text-muted-foreground">Loading dashboard...</div>
      </div>
    )
  }

  return (
    <>
      <PageHeader 
        title={`Welcome, ${orgName}`} 
        description="Overview of your AI receptionist performance." 
      />
      <EmptyState
        icon={LayoutDashboard}
        title="No dashboard yet"
        description="Get started by creating your first dashboard."
      />
    </>
  )
}
