"use client"

import { useEffect, useState, useRef } from "react"
import { PageHeader } from "@/components/layout/PageHeader"
import { Button } from "@/components/ui/button"
import { 
  Plus, 
  Edit2, 
  Trash2, 
  UploadCloud, 
  FileText, 
  Loader2, 
  ArrowRight, 
  CloudLightning, 
  RefreshCw, 
  CloudOff, 
  CheckCircle,
  HelpCircle,
  Database
} from "lucide-react"
import { DataTable } from "@/components/ui-custom/DataTable"
import { getSupabaseBrowserClient } from "@/lib/supabase/client"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"

interface Agent {
  id: string
  organization_id: string
  name: string
  description: string | null
  system_prompt: string | null
  voice_provider: string | null
  voice: string | null
  language: string | null
  status: string
  // Deployment fields
  vapi_assistant_id?: string | null
  phone_number_id?: string | null
  is_deployed?: boolean
  deployment_status?: string | null
  last_deployed_at?: string | null
}

interface KnowledgeDocument {
  id: string
  name: string
  original_filename: string
  stored_filename: string
  content_type: string
  file_size: number
  file_path: string
  status: string
  created_at: string
}

export default function AgentsPage() {
  const [activeTab, setActiveTab] = useState<"agents" | "knowledge" | "deployment">("agents")
  const [agents, setAgents] = useState<Agent[]>([])
  const [loading, setLoading] = useState(true)
  
  // Dialog Open States
  const [createOpen, setCreateOpen] = useState(false)
  const [editOpen, setEditOpen] = useState(false)
  const [deleteOpen, setDeleteOpen] = useState(false)
  const [undeployOpen, setUndeployOpen] = useState(false)
  
  // Form State for Agent
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null)
  const [name, setName] = useState("")
  const [description, setDescription] = useState("")
  const [systemPrompt, setSystemPrompt] = useState("")
  const [voiceProvider, setVoiceProvider] = useState("")
  const [voice, setVoice] = useState("")
  const [language, setLanguage] = useState("en-US")
  const [status, setStatus] = useState("active")
  
  const [formError, setFormError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  // Knowledge Base State
  const [selectedAgentId, setSelectedAgentId] = useState<string>("")
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([])
  const [loadingDocs, setLoadingDocs] = useState(false)
  
  // File Upload State
  const [dragActive, setDragActive] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [uploadError, setUploadError] = useState<string | null>(null)
  
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Deployment States
  const [deploying, setDeploying] = useState(false)
  const [deploymentError, setDeploymentError] = useState<string | null>(null)

  // Fetch agents
  async function fetchAgents() {
    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) return

      const response = await fetch("http://localhost:8000/api/v1/agents", {
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        const data = await response.json()
        setAgents(data)
        // Automatically select the first agent if none is selected
        if (data.length > 0 && !selectedAgentId) {
          setSelectedAgentId(data[0].id)
        }
      } else {
        console.error("Failed to fetch agents")
      }
    } catch (err) {
      console.error("Error fetching agents:", err)
    } finally {
      setLoading(false)
    }
  }

  // Fetch knowledge documents for a specific agent
  async function fetchDocuments(agentId: string) {
    if (!agentId) return
    setLoadingDocs(true)
    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) return

      const response = await fetch(`http://localhost:8000/api/v1/agents/${agentId}/knowledge`, {
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        const data = await response.json()
        setDocuments(data)
      } else {
        console.error("Failed to fetch documents")
      }
    } catch (err) {
      console.error("Error fetching documents:", err)
    } finally {
      setLoadingDocs(false)
    }
  }

  useEffect(() => {
    fetchAgents()
  }, [])

  useEffect(() => {
    if (selectedAgentId) {
      fetchDocuments(selectedAgentId)
    } else {
      setDocuments([])
    }
  }, [selectedAgentId])

  // Helper to update locally loaded agent state when database properties change
  const updateLocalAgentState = (updatedAgent: Agent) => {
    setAgents(prev => prev.map(a => a.id === updatedAgent.id ? updatedAgent : a))
  }

  // Open Create Dialog
  const handleOpenCreate = () => {
    setName("")
    setDescription("")
    setSystemPrompt("")
    setVoiceProvider("vapi")
    setVoice("")
    setLanguage("en-US")
    setStatus("active")
    setFormError(null)
    setCreateOpen(true)
  }

  // Open Edit Dialog
  const handleOpenEdit = (agent: Agent) => {
    setSelectedAgent(agent)
    setName(agent.name)
    setDescription(agent.description || "")
    setSystemPrompt(agent.system_prompt || "")
    setVoiceProvider(agent.voice_provider || "vapi")
    setVoice(agent.voice || "")
    setLanguage(agent.language || "en-US")
    setStatus(agent.status || "active")
    setFormError(null)
    setEditOpen(true)
  }

  // Open Delete Dialog
  const handleOpenDelete = (agent: Agent) => {
    setSelectedAgent(agent)
    setDeleteOpen(true)
  }

  // Create Agent
  const handleCreateAgent = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)
    setFormError(null)

    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Authentication session not found")

      const response = await fetch("http://localhost:8000/api/v1/agents", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${session.access_token}`
        },
        body: JSON.stringify({
          name,
          description,
          system_prompt: systemPrompt,
          voice_provider: voiceProvider,
          voice,
          language,
          status,
        })
      })

      if (response.ok) {
        setCreateOpen(false)
        fetchAgents()
      } else {
        const errData = await response.json()
        throw new Error(errData.detail || "Failed to create agent")
      }
    } catch (err: any) {
      setFormError(err.message || "An error occurred")
    } finally {
      setSubmitting(false)
    }
  }

  // Edit Agent
  const handleEditAgent = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedAgent) return
    setSubmitting(true)
    setFormError(null)

    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Authentication session not found")

      const response = await fetch(`http://localhost:8000/api/v1/agents/${selectedAgent.id}`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${session.access_token}`
        },
        body: JSON.stringify({
          name,
          description,
          system_prompt: systemPrompt,
          voice_provider: voiceProvider,
          voice,
          language,
          status,
        })
      })

      if (response.ok) {
        setEditOpen(false)
        fetchAgents()
      } else {
        const errData = await response.json()
        throw new Error(errData.detail || "Failed to update agent")
      }
    } catch (err: any) {
      setFormError(err.message || "An error occurred")
    } finally {
      setSubmitting(false)
    }
  }

  // Delete Agent
  const handleDeleteAgent = async () => {
    if (!selectedAgent) return
    setSubmitting(true)

    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Authentication session not found")

      const response = await fetch(`http://localhost:8000/api/v1/agents/${selectedAgent.id}`, {
        method: "DELETE",
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        setDeleteOpen(false)
        // Clear selection if deleted agent was selected in knowledge/deployment tabs
        if (selectedAgentId === selectedAgent.id) {
          setSelectedAgentId("")
        }
        fetchAgents()
      } else {
        console.error("Failed to delete agent")
      }
    } catch (err) {
      console.error(err)
    } finally {
      setSubmitting(false)
    }
  }

  // Upload File handler
  const handleUploadFile = async (file: File) => {
    if (!selectedAgentId) return
    
    // Check validation: max 25 MB
    const maxSizeBytes = 25 * 1024 * 1024
    if (file.size > maxSizeBytes) {
      setUploadError("File size exceeds maximum limit of 25 MB.")
      return
    }

    // Check validation: allowed types
    const allowedTypes = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "text/plain"
    ]
    if (!allowedTypes.includes(file.type)) {
      setUploadError("Unsupported file format. Allowed: PDF, DOCX, TXT.")
      return
    }

    setUploading(true)
    setUploadProgress(0)
    setUploadError(null)

    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Authentication session not found")

      const formData = new FormData()
      formData.append("file", file)

      const xhr = new XMLHttpRequest()
      xhr.open("POST", `http://localhost:8000/api/v1/agents/${selectedAgentId}/knowledge`)
      xhr.setRequestHeader("Authorization", `Bearer ${session.access_token}`)

      // Track progress
      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable) {
          const percent = Math.round((event.loaded / event.total) * 100)
          setUploadProgress(percent)
        }
      }

      xhr.onload = () => {
        setUploading(false)
        if (xhr.status === 201) {
          fetchDocuments(selectedAgentId)
        } else {
          try {
            const err = JSON.parse(xhr.responseText)
            setUploadError(err.detail || "Upload failed")
          } catch {
            setUploadError("Upload failed")
          }
        }
      }

      xhr.onerror = () => {
        setUploading(false)
        setUploadError("Network error during file upload.")
      }

      xhr.send(formData)

    } catch (err: any) {
      setUploading(false)
      setUploadError(err.message || "An error occurred during upload.")
    }
  }

  // Drag and drop handlers
  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUploadFile(e.dataTransfer.files[0])
    }
  }

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleUploadFile(e.target.files[0])
    }
  }

  // Delete Knowledge Document
  const handleDeleteDocument = async (docId: string) => {
    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) return

      const response = await fetch(`http://localhost:8000/api/v1/knowledge/${docId}`, {
        method: "DELETE",
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        fetchDocuments(selectedAgentId)
      } else {
        console.error("Failed to delete document")
      }
    } catch (err) {
      console.error(err)
    }
  }

  // ==========================================
  // Deployment Operations
  // ==========================================

  const handleDeployAgent = async () => {
    if (!selectedAgentId) return
    setDeploying(true)
    setDeploymentError(null)
    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Auth session not found")

      const response = await fetch(`http://localhost:8000/api/v1/agents/${selectedAgentId}/deploy`, {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        const updatedAgent = await response.json()
        updateLocalAgentState(updatedAgent)
      } else {
        const err = await response.json()
        throw new Error(err.detail || "Deployment failed")
      }
    } catch (err: any) {
      setDeploymentError(err.message || "An unexpected error occurred during deployment.")
    } finally {
      setDeploying(false)
    }
  }

  const handleSyncAgent = async () => {
    if (!selectedAgentId) return
    setDeploying(true)
    setDeploymentError(null)
    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Auth session not found")

      const response = await fetch(`http://localhost:8000/api/v1/agents/${selectedAgentId}/deploy`, {
        method: "PATCH",
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        const updatedAgent = await response.json()
        updateLocalAgentState(updatedAgent)
      } else {
        const err = await response.json()
        throw new Error(err.detail || "Sync failed")
      }
    } catch (err: any) {
      setDeploymentError(err.message || "An unexpected error occurred during sync.")
    } finally {
      setDeploying(false)
    }
  }

  const handleDeleteDeployment = async () => {
    if (!selectedAgentId) return
    setDeploying(true)
    setDeploymentError(null)
    try {
      const supabase = getSupabaseBrowserClient()
      const { data: { session } } = await supabase.auth.getSession()
      if (!session) throw new Error("Auth session not found")

      const response = await fetch(`http://localhost:8000/api/v1/agents/${selectedAgentId}/deploy`, {
        method: "DELETE",
        headers: {
          "Authorization": `Bearer ${session.access_token}`
        }
      })

      if (response.ok) {
        const updatedAgent = await response.json()
        updateLocalAgentState(updatedAgent)
        setUndeployOpen(false)
      } else {
        const err = await response.json()
        throw new Error(err.detail || "Failed to delete deployment")
      }
    } catch (err: any) {
      setDeploymentError(err.message || "An unexpected error occurred.")
      setUndeployOpen(false)
    } finally {
      setDeploying(false)
    }
  }

  // Utility formatters
  const formatBytes = (bytes: number, decimals = 2) => {
    if (!bytes) return "0 Bytes"
    const k = 1024
    const dm = decimals < 0 ? 0 : decimals
    const sizes = ["Bytes", "KB", "MB", "GB"]
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + " " + sizes[i]
  }

  const formatDate = (dateString: string | null | undefined) => {
    if (!dateString) return "N/A"
    const date = new Date(dateString)
    return date.toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    })
  }

  // Agent columns
  const agentColumns = [
    { key: "name", label: "Agent Name" },
    { key: "voice_provider", label: "Voice Provider" },
    { key: "voice", label: "Voice ID" },
    { key: "language", label: "Language" },
    { 
      key: "status", 
      label: "Status",
      render: (item: Agent) => (
        <span className={`inline-flex items-center rounded-md px-2 py-1 text-xs font-medium ring-1 ring-inset ${
          item.status === "active" 
            ? "bg-green-500/10 text-green-400 ring-green-500/20" 
            : "bg-yellow-500/10 text-yellow-400 ring-yellow-500/20"
        }`}>
          {item.status}
        </span>
      )
    },
    {
      key: "actions",
      label: "Actions",
      render: (item: Agent) => (
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="icon" onClick={() => handleOpenEdit(item)}>
            <Edit2 className="h-4 w-4 text-muted-foreground hover:text-foreground" />
          </Button>
          <Button variant="ghost" size="icon" onClick={() => handleOpenDelete(item)}>
            <Trash2 className="h-4 w-4 text-destructive hover:text-destructive/80" />
          </Button>
        </div>
      )
    }
  ]

  // Document columns
  const documentColumns = [
    { 
      key: "original_filename", 
      label: "Filename",
      render: (item: KnowledgeDocument) => (
        <div className="flex items-center gap-2 font-medium">
          <FileText className="h-4 w-4 text-primary" />
          <span>{item.original_filename}</span>
        </div>
      )
    },
    { 
      key: "file_size", 
      label: "Size", 
      render: (item: KnowledgeDocument) => formatBytes(item.file_size)
    },
    { 
      key: "created_at", 
      label: "Uploaded At", 
      render: (item: KnowledgeDocument) => formatDate(item.created_at)
    },
    {
      key: "actions",
      label: "Actions",
      render: (item: KnowledgeDocument) => (
        <Button variant="ghost" size="icon" onClick={() => handleDeleteDocument(item.id)}>
          <Trash2 className="h-4 w-4 text-destructive hover:text-destructive/80" />
        </Button>
      )
    }
  ]

  const selectedAgentData = agents.find((a) => a.id === selectedAgentId)

  return (
    <>
      <PageHeader 
        title="AI Agents" 
        description="Manage your AI voice assistants, upload documents, and deploy to Vapi."
        actions={
          activeTab === "agents" ? (
            <Button onClick={handleOpenCreate}>
              <Plus className="mr-2 h-4 w-4" /> Create Agent
            </Button>
          ) : null
        }
      />

      {/* Tabs Switcher */}
      <div className="mb-6 flex border-b border-border">
        <button
          onClick={() => setActiveTab("agents")}
          className={`px-4 py-2 text-sm font-medium transition-colors border-b-2 -mb-px ${
            activeTab === "agents"
              ? "border-primary text-primary"
              : "border-transparent text-muted-foreground hover:text-foreground"
          }`}
        >
          All Agents
        </button>
        <button
          onClick={() => setActiveTab("knowledge")}
          className={`px-4 py-2 text-sm font-medium transition-colors border-b-2 -mb-px ${
            activeTab === "knowledge"
              ? "border-primary text-primary"
              : "border-transparent text-muted-foreground hover:text-foreground"
          }`}
        >
          Knowledge Base
        </button>
        <button
          onClick={() => setActiveTab("deployment")}
          className={`px-4 py-2 text-sm font-medium transition-colors border-b-2 -mb-px ${
            activeTab === "deployment"
              ? "border-primary text-primary"
              : "border-transparent text-muted-foreground hover:text-foreground"
          }`}
        >
          Deployment
        </button>
      </div>
      
      {activeTab === "agents" ? (
        loading ? (
          <div className="flex h-32 items-center justify-center text-muted-foreground">
            Loading agents...
          </div>
        ) : (
          <DataTable columns={agentColumns} data={agents} />
        )
      ) : activeTab === "knowledge" ? (
        /* KNOWLEDGE BASE TAB CONTENT */
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-4">
          {/* Agent Selection Sidebar */}
          <div className="lg:col-span-1 space-y-4">
            <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider">Select Agent</h3>
            <div className="flex flex-col gap-1">
              {agents.map((agent) => (
                <button
                  key={agent.id}
                  onClick={() => setSelectedAgentId(agent.id)}
                  className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center justify-between group ${
                    selectedAgentId === agent.id
                      ? "bg-accent text-accent-foreground"
                      : "hover:bg-muted text-muted-foreground hover:text-foreground"
                  }`}
                >
                  <span className="truncate">{agent.name}</span>
                  <ArrowRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                </button>
              ))}
              {agents.length === 0 && (
                <div className="text-sm text-muted-foreground italic p-2">
                  No agents found. Please create an agent first.
                </div>
              )}
            </div>
          </div>

          {/* Upload and Documents List */}
          <div className="lg:col-span-3 space-y-6">
            {selectedAgentId ? (
              <>
                <div className="space-y-2">
                  <h3 className="text-lg font-medium">
                    Documents for {selectedAgentData?.name}
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    Upload manuals, documentation, or txt transcripts to give your agent contextual knowledge.
                  </p>
                </div>

                {/* Drag & Drop Upload Zone */}
                <div
                  onDragEnter={handleDrag}
                  onDragOver={handleDrag}
                  onDragLeave={handleDrag}
                  onDrop={handleDrop}
                  onClick={() => fileInputRef.current?.click()}
                  className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
                    dragActive
                      ? "border-primary bg-primary/5"
                      : "border-border hover:border-primary/50 hover:bg-accent/5"
                  }`}
                >
                  <input
                    ref={fileInputRef}
                    type="file"
                    className="hidden"
                    accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain"
                    onChange={handleFileInputChange}
                    disabled={uploading}
                  />
                  <div className="flex flex-col items-center justify-center gap-2">
                    <UploadCloud className="h-10 w-10 text-muted-foreground" />
                    <p className="font-medium text-sm">Drag and drop your file here, or click to browse</p>
                    <p className="text-xs text-muted-foreground">Supports PDF, DOCX, TXT up to 25 MB</p>
                  </div>
                </div>

                {/* Uploading Status */}
                {uploading && (
                  <div className="rounded-lg border bg-accent/10 p-4 space-y-2">
                    <div className="flex items-center justify-between text-xs font-medium">
                      <div className="flex items-center gap-2">
                        <Loader2 className="h-3.5 w-3.5 animate-spin text-primary" />
                        <span>Uploading document...</span>
                      </div>
                      <span>{uploadProgress}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-muted rounded-full overflow-hidden">
                      <div
                        className="h-full bg-primary transition-all duration-300"
                        style={{ width: `${uploadProgress}%` }}
                      />
                    </div>
                  </div>
                )}

                {/* Upload Error */}
                {uploadError && (
                  <div className="rounded-lg bg-destructive/15 p-3 text-xs text-destructive font-medium border border-destructive/20">
                    {uploadError}
                  </div>
                )}

                {/* Document List */}
                <div className="space-y-2">
                  <h4 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider">Uploaded Documents</h4>
                  {loadingDocs ? (
                    <div className="flex h-24 items-center justify-center text-muted-foreground text-sm">
                      <Loader2 className="h-5 w-5 animate-spin mr-2" /> Loading documents...
                    </div>
                  ) : (
                    <DataTable columns={documentColumns} data={documents} />
                  )}
                </div>
              </>
            ) : (
              <div className="border rounded-xl p-12 text-center text-muted-foreground text-sm flex flex-col items-center justify-center gap-2 bg-muted/20">
                <FileText className="h-8 w-8 text-muted-foreground/50" />
                <p>Please select an agent from the sidebar to manage their knowledge base.</p>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* DEPLOYMENT TAB CONTENT */
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-4">
          {/* Agent Selection Sidebar */}
          <div className="lg:col-span-1 space-y-4">
            <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider">Select Agent</h3>
            <div className="flex flex-col gap-1">
              {agents.map((agent) => (
                <button
                  key={agent.id}
                  onClick={() => setSelectedAgentId(agent.id)}
                  className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center justify-between group ${
                    selectedAgentId === agent.id
                      ? "bg-accent text-accent-foreground"
                      : "hover:bg-muted text-muted-foreground hover:text-foreground"
                  }`}
                >
                  <span className="truncate">{agent.name}</span>
                  <ArrowRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                </button>
              ))}
              {agents.length === 0 && (
                <div className="text-sm text-muted-foreground italic p-2">
                  No agents found. Please create an agent first.
                </div>
              )}
            </div>
          </div>

          {/* Deployment Actions & Status */}
          <div className="lg:col-span-3 space-y-6">
            {selectedAgentId ? (
              <>
                <div className="space-y-2">
                  <h3 className="text-lg font-medium">
                    Vapi Deployment for {selectedAgentData?.name}
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    Deploy this agent as an active voice assistant on Vapi's real-time communication framework.
                  </p>
                </div>

                {/* Status Dashboard Card */}
                <div className="rounded-xl border bg-card p-6 shadow-sm space-y-6">
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b pb-4">
                    <div className="space-y-1">
                      <span className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Deployment Status</span>
                      <div className="flex items-center gap-2">
                        {selectedAgentData?.is_deployed ? (
                          <>
                            <span className="relative flex h-2.5 w-2.5">
                              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-green-500"></span>
                            </span>
                            <span className="text-sm font-semibold capitalize text-green-400">
                              {selectedAgentData?.deployment_status || "Deployed"}
                            </span>
                          </>
                        ) : (
                          <>
                            <span className="h-2.5 w-2.5 rounded-full bg-muted-foreground/40"></span>
                            <span className="text-sm font-semibold text-muted-foreground">
                              Not Deployed
                            </span>
                          </>
                        )}
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-2">
                      {!selectedAgentData?.is_deployed ? (
                        <Button 
                          onClick={handleDeployAgent} 
                          disabled={deploying}
                          className="w-full sm:w-auto"
                        >
                          {deploying ? (
                            <>
                              <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Deploying...
                            </>
                          ) : (
                            <>
                              <CloudLightning className="mr-2 h-4 w-4" /> Deploy to Vapi
                            </>
                          )}
                        </Button>
                      ) : (
                        <>
                          <Button 
                            variant="outline" 
                            onClick={handleSyncAgent} 
                            disabled={deploying}
                          >
                            {deploying ? (
                              <>
                                <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Syncing...
                              </>
                            ) : (
                              <>
                                <RefreshCw className="mr-2 h-4 w-4" /> Sync / Update
                              </>
                            )}
                          </Button>
                          <Button 
                            variant="destructive" 
                            onClick={() => setUndeployOpen(true)} 
                            disabled={deploying}
                          >
                            <CloudOff className="mr-2 h-4 w-4" /> Delete Deployment
                          </Button>
                        </>
                      )}
                    </div>
                  </div>

                  {/* Info Grid */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
                    <div className="space-y-4">
                      <div className="flex items-center gap-2.5">
                        <Database className="h-4 w-4 text-muted-foreground" />
                        <div>
                          <p className="text-xs text-muted-foreground font-medium">Vapi Assistant ID</p>
                          <p className="font-mono mt-0.5 text-xs text-foreground bg-accent/35 px-2 py-1 rounded select-all break-all">
                            {selectedAgentData?.vapi_assistant_id || "None (Not Deployed)"}
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2.5">
                        <CheckCircle className="h-4 w-4 text-muted-foreground" />
                        <div>
                          <p className="text-xs text-muted-foreground font-medium">Last Deployed / Synced</p>
                          <p className="font-medium mt-0.5 text-foreground">
                            {formatDate(selectedAgentData?.last_deployed_at)}
                          </p>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-4">
                      <div className="flex items-center gap-2.5">
                        <HelpCircle className="h-4 w-4 text-muted-foreground" />
                        <div>
                          <p className="text-xs text-muted-foreground font-medium">Associated Knowledge Docs</p>
                          <p className="font-medium mt-0.5 text-foreground">
                            {documents.length} document(s) uploaded
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2.5">
                        <CloudLightning className="h-4 w-4 text-muted-foreground" />
                        <div>
                          <p className="text-xs text-muted-foreground font-medium">Active Configuration</p>
                          <p className="font-medium mt-0.5 text-foreground">
                            {selectedAgentData?.voice_provider || "N/A"} ({selectedAgentData?.voice || "N/A"})
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Error Banner */}
                {deploymentError && (
                  <div className="rounded-lg bg-destructive/15 p-3.5 text-sm text-destructive font-medium border border-destructive/20">
                    {deploymentError}
                  </div>
                )}
              </>
            ) : (
              <div className="border rounded-xl p-12 text-center text-muted-foreground text-sm flex flex-col items-center justify-center gap-2 bg-muted/20">
                <CloudLightning className="h-8 w-8 text-muted-foreground/50" />
                <p>Please select an agent from the sidebar to manage their Vapi deployment.</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* CREATE AGENT DIALOG */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent className="sm:max-w-md max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Create AI Agent</DialogTitle>
          </DialogHeader>
          {formError && (
            <div className="rounded bg-destructive/15 p-2.5 text-xs text-destructive font-medium border border-destructive/20">
              {formError}
            </div>
          )}
          <form onSubmit={handleCreateAgent} className="space-y-4">
            <div className="space-y-1">
              <Label htmlFor="name">Agent Name</Label>
              <Input id="name" required value={name} onChange={(e) => setName(e.target.value)} disabled={submitting} />
            </div>
            
            <div className="space-y-1">
              <Label htmlFor="description">Description</Label>
              <Input id="description" value={description} onChange={(e) => setDescription(e.target.value)} disabled={submitting} />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <Label htmlFor="provider">Voice Provider</Label>
                <select
                  id="provider"
                  className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50"
                  value={voiceProvider}
                  onChange={(e) => setVoiceProvider(e.target.value)}
                  disabled={submitting}
                >
                  <option value="vapi">Vapi</option>
                  <option value="retell">Retell</option>
                  <option value="elevenlabs">ElevenLabs</option>
                </select>
              </div>
              <div className="space-y-1">
                <Label htmlFor="voice">Voice ID</Label>
                <Input id="voice" value={voice} onChange={(e) => setVoice(e.target.value)} disabled={submitting} />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <Label htmlFor="language">Language</Label>
                <Input id="language" value={language} onChange={(e) => setLanguage(e.target.value)} disabled={submitting} />
              </div>
              <div className="space-y-1">
                <Label htmlFor="status">Status</Label>
                <select
                  id="status"
                  className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50"
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                  disabled={submitting}
                >
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
            </div>

            <div className="space-y-1">
              <Label htmlFor="systemPrompt">System Prompt</Label>
              <Textarea
                id="systemPrompt"
                rows={4}
                value={systemPrompt}
                onChange={(e) => setSystemPrompt(e.target.value)}
                disabled={submitting}
                placeholder="Describe your assistant's personality and goals..."
              />
            </div>

            <DialogFooter>
              <Button type="submit" disabled={submitting}>
                {submitting ? "Creating..." : "Create Agent"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* EDIT AGENT DIALOG */}
      <Dialog open={editOpen} onOpenChange={setEditOpen}>
        <DialogContent className="sm:max-w-md max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Edit AI Agent</DialogTitle>
          </DialogHeader>
          {formError && (
            <div className="rounded bg-destructive/15 p-2.5 text-xs text-destructive font-medium border border-destructive/20">
              {formError}
            </div>
          )}
          <form onSubmit={handleEditAgent} className="space-y-4">
            <div className="space-y-1">
              <Label htmlFor="edit-name">Agent Name</Label>
              <Input id="edit-name" required value={name} onChange={(e) => setName(e.target.value)} disabled={submitting} />
            </div>
            
            <div className="space-y-1">
              <Label htmlFor="edit-description">Description</Label>
              <Input id="edit-description" value={description} onChange={(e) => setDescription(e.target.value)} disabled={submitting} />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <Label htmlFor="edit-provider">Voice Provider</Label>
                <select
                  id="edit-provider"
                  className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50"
                  value={voiceProvider}
                  onChange={(e) => setVoiceProvider(e.target.value)}
                  disabled={submitting}
                >
                  <option value="vapi">Vapi</option>
                  <option value="retell">Retell</option>
                  <option value="elevenlabs">ElevenLabs</option>
                </select>
              </div>
              <div className="space-y-1">
                <Label htmlFor="edit-voice">Voice ID</Label>
                <Input id="edit-voice" value={voice} onChange={(e) => setVoice(e.target.value)} disabled={submitting} />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <Label htmlFor="edit-language">Language</Label>
                <Input id="edit-language" value={language} onChange={(e) => setLanguage(e.target.value)} disabled={submitting} />
              </div>
              <div className="space-y-1">
                <Label htmlFor="edit-status">Status</Label>
                <select
                  id="edit-status"
                  className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50"
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                  disabled={submitting}
                >
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
            </div>

            <div className="space-y-1">
              <Label htmlFor="edit-systemPrompt">System Prompt</Label>
              <Textarea
                id="edit-systemPrompt"
                rows={4}
                value={systemPrompt}
                onChange={(e) => setSystemPrompt(e.target.value)}
                disabled={submitting}
              />
            </div>

            <DialogFooter>
              <Button type="submit" disabled={submitting}>
                {submitting ? "Saving..." : "Save Changes"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* DELETE AGENT CONFIRM DIALOG */}
      <Dialog open={deleteOpen} onOpenChange={setDeleteOpen}>
        <DialogContent className="sm:max-w-sm">
          <DialogHeader>
            <DialogTitle>Delete Agent</DialogTitle>
          </DialogHeader>
          <div className="py-2 text-muted-foreground text-sm">
            Are you sure you want to delete <span className="font-semibold text-foreground">{selectedAgent?.name}</span>? This action cannot be undone.
          </div>
          <DialogFooter className="gap-2 sm:gap-0">
            <Button variant="outline" onClick={() => setDeleteOpen(false)} disabled={submitting}>Cancel</Button>
            <Button variant="destructive" onClick={handleDeleteAgent} disabled={submitting}>
              {submitting ? "Deleting..." : "Delete"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* UNDEPLOY CONFIRMATION DIALOG */}
      <Dialog open={undeployOpen} onOpenChange={setUndeployOpen}>
        <DialogContent className="sm:max-w-sm">
          <DialogHeader>
            <DialogTitle>Delete Deployment</DialogTitle>
          </DialogHeader>
          <div className="py-2 text-muted-foreground text-sm">
            Are you sure you want to delete the Vapi assistant for <span className="font-semibold text-foreground">{selectedAgentData?.name}</span>? This will remove the assistant on Vapi and clear deployment records.
          </div>
          <DialogFooter className="gap-2 sm:gap-0">
            <Button variant="outline" onClick={() => setUndeployOpen(false)} disabled={deploying}>Cancel</Button>
            <Button variant="destructive" onClick={handleDeleteDeployment} disabled={deploying}>
              {deploying ? "Deleting..." : "Delete Deployment"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}
