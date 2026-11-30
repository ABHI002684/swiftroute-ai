
import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import {
  Bot,
  Check,
  Copy,
  LoaderCircle,
  MessageSquare,
  MoreHorizontal,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
  Send,
  Sparkles,
  Trash2,
  User,
  X,
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import remarkBreaks from 'remark-breaks'
import api from '../../services/api'
import './Assistant.css'

interface AssistantResponse {
  conversation_id: string
  question: string
  intent: string
  answer: string
  provider: 'local' | 'cloud' | 'groq' | 'openrouter'
  model: string
}

interface ChatMessage {
  id?: number
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

interface ConversationSummary {
  id: string
  title: string
  created_at: string
  updated_at: string
}

interface ConversationDetail {
  id: string
  messages: {
    id: number
    role: 'user' | 'assistant'
    content: string
    created_at: string
  }[]
}

const suggestions = [
  'Give me an overview of deliveries',
  'Show high-risk deliveries',
  'Which employees have the highest workload?',
  'Show delayed deliveries',
]

function Assistant() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [question, setQuestion] = useState('')
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [conversations, setConversations] = useState<ConversationSummary[]>([])
  const [loading, setLoading] = useState(false)
  const [historyLoading, setHistoryLoading] = useState(true)
  const [error, setError] = useState('')
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [openMenuId, setOpenMenuId] = useState<string | null>(null)
  const [deletingId, setDeletingId] = useState<string | null>(null)

  const messagesEndRef = useRef<HTMLDivElement>(null)

  const loadConversations = useCallback(async () => {
    try {
      const response = await api.get<ConversationSummary[]>(
        '/assistant/conversations',
      )
      setConversations(response.data)
    } catch {
      setError('Unable to load chat history.')
    } finally {
      setHistoryLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadConversations()
  }, [loadConversations])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const sendQuestion = async (value: string) => {
    const trimmedQuestion = value.trim()

    if (!trimmedQuestion || loading) return

    setMessages((current) => [
      ...current,
      {
        role: 'user',
        content: trimmedQuestion,
        timestamp: new Date(),
      },
    ])

    setQuestion('')
    setError('')
    setLoading(true)

    try {
      const response = await api.post<AssistantResponse>(
        '/assistant/chat',
        {
          question: trimmedQuestion,
          conversation_id: conversationId,
        },
      )

      const result = response.data

      setConversationId(result.conversation_id)

      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: result.answer,
          timestamp: new Date(),
        },
      ])

      await loadConversations()
    } catch {
      setError(
        'Unable to get a response. Please check the backend connection and try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    void sendQuestion(question)
  }

  const startNewChat = () => {
    if (loading) return

    setMessages([])
    setConversationId(null)
    setQuestion('')
    setError('')
    setCopiedIndex(null)
    setOpenMenuId(null)
  }

  const openConversation = async (id: string) => {
    if (loading || id === conversationId) return

    setError('')
    setHistoryLoading(true)
    setOpenMenuId(null)

    try {
      const response = await api.get<ConversationDetail>(
        `/assistant/conversations/${id}`,
      )

      setConversationId(response.data.id)
      setMessages(
        response.data.messages.map((message) => ({
          id: message.id,
          role: message.role,
          content: message.content,
          timestamp: new Date(message.created_at),
        })),
      )
      setQuestion('')
      setCopiedIndex(null)
    } catch {
      setError('Unable to load this conversation.')
    } finally {
      setHistoryLoading(false)
    }
  }

  const deleteConversation = async (id: string) => {
    if (loading || deletingId) return

    const confirmed = window.confirm(
      'Are you sure you want to delete this conversation?',
    )

    if (!confirmed) {
      setOpenMenuId(null)
      return
    }

    setDeletingId(id)
    setOpenMenuId(null)
    setError('')

    try {
      await api.delete(`/assistant/conversations/${id}`)

      setConversations((current) =>
        current.filter((conversation) => conversation.id !== id),
      )

      if (conversationId === id) {
        setMessages([])
        setConversationId(null)
        setQuestion('')
        setCopiedIndex(null)
      }
    } catch {
      setError('Unable to delete this conversation.')
    } finally {
      setDeletingId(null)
    }
  }

  const copyMessage = async (content: string, index: number) => {
    try {
      await navigator.clipboard.writeText(content)
      setCopiedIndex(index)
    } catch {
      setError('Unable to copy the response. Please try again.')
    }
  }

  const formatDate = (value: string) => {
    const date = new Date(value)
    const now = new Date()

    if (date.toDateString() === now.toDateString()) {
      return 'Today'
    }

    const yesterday = new Date(now)
    yesterday.setDate(now.getDate() - 1)

    if (date.toDateString() === yesterday.toDateString()) {
      return 'Yesterday'
    }

    return date.toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
    })
  }

  return (
    <div className="dashboard-content assistant-page">
      <div className="page-heading">
        <div>
          <div className="eyebrow">INTELLIGENT OPERATIONS</div>
          <h1>AI Logistics Assistant</h1>
          <p>Ask questions about deliveries, employees, and operations.</p>
        </div>
      </div>

      <section className={`assistant-workspace ${sidebarOpen ? '' : 'sidebar-collapsed'}`}>
        <aside className="assistant-history">
          <div className="assistant-history-header">
            <strong>Chat history</strong>
            <button
              type="button"
              onClick={() => setSidebarOpen(false)}
              title="Collapse sidebar"
              aria-label="Collapse chat history"
            >
              <PanelLeftClose size={18} />
            </button>
          </div>

          <button
            type="button"
            className="assistant-history-new"
            onClick={startNewChat}
            disabled={loading}
          >
            <Plus size={17} />
            New chat
          </button>

          <div className="assistant-history-label">Recent conversations</div>

          <div className="assistant-history-list">
            {historyLoading && conversations.length === 0 ? (
              <div className="assistant-history-loading">
                <LoaderCircle size={16} className="spin" />
                Loading chats...
              </div>
            ) : conversations.length === 0 ? (
              <div className="assistant-history-empty">
                No conversations yet.
              </div>
            ) : (
              conversations.map((conversation) => (
                <div
                  className={`assistant-history-item ${
                    conversationId === conversation.id ? 'active' : ''
                  }`}
                  key={conversation.id}
                >
                  <button
                    type="button"
                    className="assistant-history-select"
                    onClick={() => void openConversation(conversation.id)}
                    disabled={loading || deletingId === conversation.id}
                    title={conversation.title}
                  >
                    <MessageSquare size={15} />
                    <span>{conversation.title}</span>
                  </button>

                  <button
                    type="button"
                    className="assistant-history-menu-trigger"
                    onClick={() =>
                      setOpenMenuId((current) =>
                        current === conversation.id ? null : conversation.id,
                      )
                    }
                    aria-label="Conversation options"
                    title="Conversation options"
                  >
                    <MoreHorizontal size={17} />
                  </button>

                  {openMenuId === conversation.id && (
                    <div className="assistant-history-menu">
                      <button
                        type="button"
                        onClick={() => void deleteConversation(conversation.id)}
                        disabled={deletingId === conversation.id}
                      >
                        <Trash2 size={14} />
                        Delete chat
                      </button>
                    </div>
                  )}

                  <span className="assistant-history-date">
                    {formatDate(conversation.updated_at)}
                  </span>
                </div>
              ))
            )}
          </div>

          <div className="assistant-history-footer">
            <span>{conversations.length} conversations</span>
          </div>
        </aside>

        <div className="assistant-main">
          <div className="assistant-chat-header">
            {!sidebarOpen && (
              <button
                type="button"
                className="assistant-sidebar-toggle"
                onClick={() => setSidebarOpen(true)}
                title="Show chat history"
                aria-label="Show chat history"
              >
                <PanelLeftOpen size={19} />
              </button>
            )}

            <div className="assistant-header-icon">
              <Bot size={21} />
            </div>

            <div>
              <strong>SwiftRoute Assistant</strong>
              <span>
                <i />
                Operations assistant
              </span>
            </div>

            <button
              type="button"
              className="assistant-mobile-history"
              onClick={() => setSidebarOpen((current) => !current)}
              aria-label="Toggle chat history"
            >
              {sidebarOpen ? <X size={19} /> : <PanelLeftOpen size={19} />}
            </button>
          </div>

          <div className="assistant-messages">
            {messages.length === 0 ? (
              <div className="assistant-welcome">
                <div className="assistant-welcome-icon">
                  <Sparkles size={25} />
                </div>

                <h2>How can I help with your operations?</h2>
                <p>
                  Ask me about delivery performance, delayed shipments,
                  employee workloads, and delivery risks.
                </p>

                <div className="assistant-suggestions">
                  {suggestions.map((suggestion) => (
                    <button
                      key={suggestion}
                      onClick={() => void sendQuestion(suggestion)}
                      disabled={loading}
                    >
                      <MessageSquare size={15} />
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="assistant-message-list">
                {messages.map((message, index) => (
                  <article
                    className={`assistant-message ${message.role}`}
                    key={message.id ?? `${index}-${message.timestamp.getTime()}`}
                  >
                    <div className="assistant-message-avatar">
                      {message.role === 'assistant' ? (
                        <Bot size={17} />
                      ) : (
                        <User size={17} />
                      )}
                    </div>

                    <div className="assistant-message-body">
                      <div className="assistant-message-meta">
                        <strong>
                          {message.role === 'assistant'
                            ? 'SwiftRoute Assistant'
                            : 'You'}
                        </strong>
                        <span>
                          {message.timestamp.toLocaleTimeString('en-IN', {
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </span>
                      </div>

                      <div className="assistant-message-content">
                        {message.role === 'assistant' ? (
                          <>
                            <ReactMarkdown
                              remarkPlugins={[remarkGfm, remarkBreaks]}
                            >
                              {message.content}
                            </ReactMarkdown>

                            <div className="assistant-message-actions">
                              <button
                                type="button"
                                onClick={() =>
                                  void copyMessage(message.content, index)
                                }
                                aria-label="Copy response"
                                title="Copy response"
                              >
                                {copiedIndex === index ? (
                                  <Check size={15} />
                                ) : (
                                  <Copy size={15} />
                                )}
                                {copiedIndex === index ? 'Copied' : 'Copy'}
                              </button>
                            </div>
                          </>
                        ) : (
                          <p className="assistant-user-text">
                            {message.content}
                          </p>
                        )}
                      </div>
                    </div>
                  </article>
                ))}

                {loading && (
                  <div className="assistant-message assistant">
                    <div className="assistant-message-avatar">
                      <Bot size={17} />
                    </div>
                    <div className="assistant-message-body">
                      <div className="assistant-message-meta">
                        <strong>SwiftRoute Assistant</strong>
                      </div>
                      <div className="assistant-typing">
                        <LoaderCircle size={16} className="spin" />
                        Analysing your request...
                      </div>
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>
            )}
          </div>

          {error && (
            <div className="assistant-error" role="alert">
              {error}
              <button type="button" onClick={() => setError('')}>
                Dismiss
              </button>
            </div>
          )}

          <form className="assistant-input-area" onSubmit={handleSubmit}>
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask anything about your logistics operations..."
              rows={2}
              disabled={loading}
              onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey) {
                  event.preventDefault()
                  void sendQuestion(question)
                }
              }}
            />

            <div className="assistant-input-footer">
              <span>Press Enter to send · Shift + Enter for a new line</span>
              <button
                type="submit"
                disabled={loading || !question.trim()}
                aria-label="Send message"
              >
                {loading ? (
                  <LoaderCircle size={17} className="spin" />
                ) : (
                  <Send size={17} />
                )}
                Send
              </button>
            </div>
          </form>

          <div className="assistant-disclaimer">
            AI-generated operational insights. Verify critical decisions
            against your delivery records.
          </div>
        </div>
      </section>
    </div>
  )
}

export default Assistant
