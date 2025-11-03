import { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card.tsx';
import { Button } from '../components/ui/Button';
import { Settings as SettingsIcon, Check } from 'lucide-react';
import { apiService } from '../services/api';
import { useStore } from '../store/useStore';

const strategies = [
  {
    id: 'balanced',
    name: 'Balanced',
    description: 'Smart routing based on task complexity and requirements',
    icon: '⚖️',
  },
  {
    id: 'cost_optimized',
    name: 'Cost Optimized',
    description: 'Always use the cheapest available model',
    icon: '💰',
  },
  {
    id: 'speed_optimized',
    name: 'Speed Optimized',
    description: 'Always use the fastest available model',
    icon: '⚡',
  },
  {
    id: 'quality_optimized',
    name: 'Quality Optimized',
    description: 'Use the best model for each task type',
    icon: '⭐',
  },
  {
    id: 'round_robin',
    name: 'Round Robin',
    description: 'Distribute requests evenly across all models',
    icon: '🔄',
  },
];

export default function SettingsPage() {
  const { models, currentStrategy, setStrategy } = useStore();
  const [loading, setLoading] = useState(false);

  const handleStrategyChange = async (strategyId: string) => {
    setLoading(true);
    try {
      await apiService.updateStrategy(strategyId);
      setStrategy(strategyId);
    } catch (error) {
      console.error('Failed to update strategy:', error);
      alert('Failed to update strategy');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Settings</h2>
        <p className="text-muted-foreground">
          Configure routing strategy and model preferences
        </p>
      </div>

      {/* Routing Strategy */}
      <Card>
        <CardHeader>
          <CardTitle>Routing Strategy</CardTitle>
          <CardDescription>
            Choose how the orchestrator selects models for your queries
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {strategies.map((strategy) => {
            const isActive = currentStrategy === strategy.id;
            return (
              <button
                key={strategy.id}
                onClick={() => handleStrategyChange(strategy.id)}
                disabled={loading || isActive}
                className={`
                  w-full text-left p-4 rounded-lg border-2 transition-all
                  ${isActive
                    ? 'border-primary bg-primary/5'
                    : 'border-border hover:border-primary/50 hover:bg-accent'
                  }
                  disabled:opacity-50 disabled:cursor-not-allowed
                `}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <span className="text-2xl">{strategy.icon}</span>
                    <div>
                      <h3 className="font-semibold flex items-center gap-2">
                        {strategy.name}
                        {isActive && (
                          <Check className="w-4 h-4 text-primary" />
                        )}
                      </h3>
                      <p className="text-sm text-muted-foreground mt-1">
                        {strategy.description}
                      </p>
                    </div>
                  </div>
                </div>
              </button>
            );
          })}
        </CardContent>
      </Card>

      {/* Registered Models */}
      <Card>
        <CardHeader>
          <CardTitle>Registered Models</CardTitle>
          <CardDescription>
            {models.length} model{models.length !== 1 ? 's' : ''} available for orchestration
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {models.map((model) => (
              <div
                key={model.name}
                className="p-4 rounded-lg border bg-card"
              >
                <div className="flex items-start justify-between">
                  <div className="space-y-2 flex-1">
                    <div>
                      <h4 className="font-semibold">{model.name}</h4>
                      <p className="text-sm text-muted-foreground">
                        {model.model_id}
                      </p>
                    </div>
                    
                    <div className="flex flex-wrap gap-2">
                      {model.capabilities.map((cap) => (
                        <span
                          key={cap}
                          className="px-2 py-1 text-xs bg-secondary rounded-md"
                        >
                          {cap}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="text-right space-y-1 text-sm ml-4">
                    <div>
                      <span className="font-medium">{model.avg_latency_ms}ms</span>
                      <p className="text-xs text-muted-foreground">latency</p>
                    </div>
                    <div>
                      <span className="font-medium">
                        ${model.cost_per_1k_tokens === 0 
                          ? 'Free' 
                          : model.cost_per_1k_tokens.toFixed(4)
                        }
                      </span>
                      <p className="text-xs text-muted-foreground">per 1K tokens</p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* API Information */}
      <Card>
        <CardHeader>
          <CardTitle>API Information</CardTitle>
          <CardDescription>Backend API details</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-muted-foreground">Backend URL:</span>
            <span className="font-mono">
              {import.meta.env.VITE_API_URL || 'http://localhost:8080'}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-muted-foreground">Documentation:</span>
            <a
              href={`${import.meta.env.VITE_API_URL || 'http://localhost:8080'}/docs`}
              target="_blank"
              rel="noopener noreferrer"
              className="text-primary hover:underline"
            >
              API Docs ↗
            </a>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}