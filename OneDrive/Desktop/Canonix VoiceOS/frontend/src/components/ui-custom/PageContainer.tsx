import * as React from "react"
import { cn } from "@/lib/utils"

export function PageContainer({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("container mx-auto max-w-7xl px-4 py-8", className)} {...props} />
  )
}
