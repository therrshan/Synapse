import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Send, Loader2, Trash2, Plus } from 'lucide-react';
import { apiService } from '../services/api';
import { useStore } from '../store/useStore';

export default function Chat() {
  const [query, setQuery] = useState('');
  const [maxTokens, setMaxTokens] = useState(500);
  const { 
    chatHistory, 
    addChatMessage, 
    clearChatHistory, 
    isLoading, 
    setLoading, 
    models,
    currentSessionId,
    createNewSession
  } = useStore();

  const handleSend = async () => {
    if (!query.trim() || isLoading) return;

    setLoading(true);
    try {
      // Send with current session ID
      console.log('Sending with session ID:', currentSessionId);
      
      const response = await apiService.chat({
        query: query.trim(),
        max_tokens: maxTokens,
      }, currentSessionId || undefined);
      
      console.log('Received response with session:', response.metadata?.session_id);
      
      addChatMessage(response);
      setQuery('');
    } catch (error) {
      console.error('Chat failed:', error);
      alert('Failed to send message. Check console for details.');
    } finally {
      setLoading(false);
    }
  };

  const handleClearHistory = () => {
    clearChatHistory();
  };

  const handleNewConversation = () => {
    createNewSession();
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Chat</h2>
          <p className="text-muted-foreground">
            Intelligent model routing • {currentSessionId ? 'Session active' : 'New session'}
          </p>
        </div>
        <div className="flex gap-2">
          {chatHistory.length > 0 && (
            <>
              <Button
                variant="outline"
                size="sm"
                onClick={handleNewConversation}
              >
                <Plus className="w-4 h-4 mr-2" />
                New Chat
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={handleClearHistory}
              >
                <Trash2 className="w-4 h-4 mr-2" />
                Clear History
              </Button>
            </>
          )}
        </div>
      </div>

      {/* Chat Messages */}
      <Card className="min-h-[500px] flex flex-col">
        <CardContent className="flex-1 p-6 space-y-4 overflow-y-auto">
          {chatHistory.length === 0 ? (
            <div className="h-full flex items-center justify-center text-center">
              <div>
                <p className="text-lg font-medium mb-2">No messages yet</p>
                <p className="text-sm text-muted-foreground">
                  Start a conversation and watch the orchestrator route to the best model
                </p>
                <div className="mt-4 grid grid-cols-2 gap-2 max-w-md mx-auto">
                  {[
                    "What is machine learning?",
                    "Write a Python function",
                    "Explain quantum computing",
                    "What's the weather like?"
                  ].map((example, idx) => (
                    <button
                      key={idx}
                      onClick={() => setQuery(example)}
                      className="p-2 text-xs border rounded hover:bg-accent transition-colors text-left"
                    >
                      {example}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            chatHistory.map((message, idx) => (
              <div key={idx} className="space-y-3">
                {/* User Query */}
                <div className="flex justify-end">
                  <div className="bg-primary text-primary-foreground rounded-lg px-4 py-2 max-w-[80%]">
                    {message.query}
                  </div>
                </div>

                {/* Model Response */}
                <div className="space-y-2">
                  <div className="bg-muted rounded-lg px-4 py-3 max-w-[80%]">
                    <p className="whitespace-pre-wrap">{message.response}</p>
                  </div>
                  <div className="flex gap-3 text-xs text-muted-foreground px-2">
                    <span className="font-medium text-primary">{message.model_used}</span>
                    <span>•</span>
                    <span>{message.task_type}</span>
                    <span>•</span>
                    <span>{message.latency_ms.toFixed(0)}ms</span>
                    <span>•</span>
                    <span>{message.tokens_used} tokens</span>
                    {message.cost_estimate > 0 && (
                      <>
                        <span>•</span>
                        <span>${message.cost_estimate.toFixed(6)}</span>
                      </>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}

          {/* Loading indicator */}
          {isLoading && (
            <div className="flex justify-center py-4">
              <Loader2 className="w-6 h-6 animate-spin text-primary" />
            </div>
          )}
        </CardContent>

        {/* Input Area */}
        <div className="border-t p-4 space-y-3">
          <div className="flex gap-2">
            <Input
              placeholder="Type your message..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={isLoading}
              className="flex-1"
            />
            <Button
              onClick={handleSend}
              disabled={!query.trim() || isLoading}
            >
              {isLoading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </Button>
          </div>

          <div className="flex items-center gap-4 text-sm">
            <label className="flex items-center gap-2">
              <span className="text-muted-foreground">Max Tokens:</span>
              <Input
                type="number"
                value={maxTokens}
                onChange={(e) => setMaxTokens(parseInt(e.target.value) || 500)}
                className="w-24"
                min={50}
                max={4000}
              />
            </label>
            <span className="text-muted-foreground">
              {models.length} models available
            </span>
          </div>
        </div>
      </Card>
    </div>
  );
}