"use client"

import { SidebarProvider } from "@/components/ui/sidebar"
import { AppSidebar } from "@/components/layout/AppSidebar"
import { AppHeader } from "@/components/layout/AppHeader"

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <SidebarProvider>
      <AppSidebar />
      <div className="flex flex-col flex-1 min-h-screen w-full relative">
        <AppHeader />
        <main className="flex-1 overflow-x-hidden p-6 max-w-[1400px] mx-auto w-full">
          {children}
        </main>
      </div>
    </SidebarProvider>
  )
}
