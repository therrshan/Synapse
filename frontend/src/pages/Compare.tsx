import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card.tsx';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input.tsx';
import { GitCompare, Loader2 } from 'lucide-react';
import { apiService } from '../services/api';
import type { ChatResponse } from '../services/api';
import { useStore } from '../store/useStore';

export default function Compare() {
  const [query, setQuery] = useState('');
  const [numModels, setNumModels] = useState(2);
  const [responses, setResponses] = useState<ChatResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const { models } = useStore();

  const handleCompare = async () => {
    if (!query.trim() || loading) return;

    setLoading(true);
    setResponses([]);
    
    try {
      const result = await apiService.compareModels({
        query: query.trim(),
        num_models: Math.min(numModels, models.length),
        max_tokens: 200,
      });
      
      setResponses(result.responses);
    } catch (error) {
      console.error('Comparison failed:', error);
      alert('Failed to compare models. Check console for details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Model Comparison</h2>
        <p className="text-muted-foreground">
          Compare responses from multiple models side-by-side
        </p>
      </div>

      {/* Input Card */}
      <Card>
        <CardHeader>
          <CardTitle>Compare Models</CardTitle>
          <CardDescription>
            Send the same query to multiple models and compare their responses
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="text-sm font-medium mb-2 block">Query</label>
            <Input
              placeholder="e.g., Explain what an API is in simple terms"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleCompare()}
            />
          </div>

          <div className="flex gap-4 items-end">
            <div className="flex-1">
              <label className="text-sm font-medium mb-2 block">
                Number of Models
              </label>
              <Input
                type="number"
                min={2}
                max={models.length}
                value={numModels}
                onChange={(e) => setNumModels(parseInt(e.target.value) || 2)}
              />
            </div>

            <Button
              onClick={handleCompare}
              disabled={!query.trim() || loading}
              className="px-8"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Comparing...
                </>
              ) : (
                <>
                  <GitCompare className="w-4 h-4 mr-2" />
                  Compare
                </>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Results Grid */}
      {responses.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {responses.map((response, idx) => (
            <Card key={idx}>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle className="text-lg">{response.model_used}</CardTitle>
                  <span className="text-xs px-2 py-1 bg-primary/10 text-primary rounded-full">
                    {response.task_type}
                  </span>
                </div>
                <CardDescription className="space-y-1">
                  <div className="flex gap-3 text-xs">
                    <span>⚡ {response.latency_ms.toFixed(0)}ms</span>
                    <span>📝 {response.tokens_used} tokens</span>
                    {response.cost_estimate > 0 && (
                      <span>💰 ${response.cost_estimate.toFixed(6)}</span>
                    )}
                  </div>
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="prose prose-sm max-w-none">
                  <p className="whitespace-pre-wrap text-sm leading-relaxed">
                    {response.response}
                  </p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Empty State */}
      {responses.length === 0 && !loading && (
        <Card className="py-12">
          <CardContent className="text-center">
            <GitCompare className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <p className="text-lg font-medium mb-2">No comparison yet</p>
            <p className="text-sm text-muted-foreground">
              Enter a query above and click Compare to see responses from multiple models
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}