import { useEffect, useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card.tsx';
import { Activity, Zap, DollarSign, MessageSquare } from 'lucide-react';
import { apiService } from '../services/api';
import type { HealthCheckResponse } from '../services/api';
import { useStore } from '../store/useStore';

export default function Dashboard() {
  const { models, chatHistory, currentStrategy } = useStore();
  const [health, setHealth] = useState<HealthCheckResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadHealth = async () => {
      try {
        const data = await apiService.checkHealth();
        setHealth(data);
      } catch (error) {
        console.error('Failed to load health:', error);
      } finally {
        setLoading(false);
      }
    };
    loadHealth();
  }, []);

  // Calculate stats
  const totalTokens = chatHistory.reduce((sum, msg) => sum + msg.tokens_used, 0);
  const totalCost = chatHistory.reduce((sum, msg) => sum + msg.cost_estimate, 0);
  const avgLatency = chatHistory.length > 0
    ? chatHistory.reduce((sum, msg) => sum + msg.latency_ms, 0) / chatHistory.length
    : 0;

  const stats = [
    {
      title: 'Total Requests',
      value: chatHistory.length.toString(),
      icon: MessageSquare,
      color: 'text-blue-500',
    },
    {
      title: 'Avg Latency',
      value: `${avgLatency.toFixed(0)}ms`,
      icon: Zap,
      color: 'text-yellow-500',
    },
    {
      title: 'Total Tokens',
      value: totalTokens.toLocaleString(),
      icon: Activity,
      color: 'text-green-500',
    },
    {
      title: 'Total Cost',
      value: `$${totalCost.toFixed(4)}`,
      icon: DollarSign,
      color: 'text-purple-500',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Dashboard</h2>
        <p className="text-muted-foreground">
          Multi-model LLM orchestration overview
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.title}>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">
                  {stat.title}
                </CardTitle>
                <Icon className={`h-4 w-4 ${stat.color}`} />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stat.value}</div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Models Status */}
      <Card>
        <CardHeader>
          <CardTitle>Models Status</CardTitle>
          <CardDescription>
            {health ? `${health.healthy_count}/${health.total_count} models healthy` : 'Loading...'}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-muted-foreground">Loading health status...</div>
          ) : (
            <div className="space-y-3">
              {models.map((model) => {
                const isHealthy = health?.models[model.name];
                return (
                  <div
                    key={model.name}
                    className="flex items-center justify-between p-3 rounded-lg border"
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className={`w-2 h-2 rounded-full ${
                          isHealthy ? 'bg-green-500' : 'bg-red-500'
                        }`}
                      />
                      <div>
                        <p className="font-medium">{model.name}</p>
                        <p className="text-sm text-muted-foreground">
                          {model.model_type} • {model.capabilities.join(', ')}
                        </p>
                      </div>
                    </div>
                    <div className="text-right text-sm">
                      <p className="font-medium">~{model.avg_latency_ms}ms</p>
                      <p className="text-muted-foreground">
                        ${model.cost_per_1k_tokens.toFixed(4)}/1K
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Current Strategy */}
      <Card>
        <CardHeader>
          <CardTitle>Routing Strategy</CardTitle>
          <CardDescription>Current model selection strategy</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-2">
            <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm font-medium">
              {currentStrategy}
            </span>
            <span className="text-sm text-muted-foreground">
              Change in Settings
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Recent Activity */}
      {chatHistory.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>Last {Math.min(5, chatHistory.length)} requests</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {chatHistory.slice(-5).reverse().map((msg, idx) => (
                <div
                  key={idx}
                  className="flex items-start justify-between p-3 rounded-lg border"
                >
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">{msg.query}</p>
                    <div className="flex gap-4 mt-1 text-xs text-muted-foreground">
                      <span>Model: {msg.model_used}</span>
                      <span>Task: {msg.task_type}</span>
                      <span>Tokens: {msg.tokens_used}</span>
                    </div>
                  </div>
                  <div className="text-xs text-muted-foreground whitespace-nowrap ml-4">
                    {msg.latency_ms.toFixed(0)}ms
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}