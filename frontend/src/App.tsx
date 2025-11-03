import { useState, useEffect } from 'react';
import { Brain, MessageSquare, GitCompare, Settings, Activity, BarChart3 } from 'lucide-react';
import Dashboard from './pages/Dashboard.tsx';
import Chat from './pages/Chat.tsx';
import Compare from './pages/Compare.tsx';
import SettingsPage from './pages/Settings.tsx';
import Analytics from './pages/Analytics.tsx';
import { apiService } from './services/api.ts';
import { useStore } from './store/useStore.ts';

type Page = 'dashboard' | 'chat' | 'compare' | 'analytics' | 'settings';

function App() {
  const [currentPage, setCurrentPage] = useState<Page>('dashboard');
  const { setModels, setStrategy } = useStore();

  useEffect(() => {
    // Load initial data
    const loadData = async () => {
      try {
        const [modelsData, strategyData] = await Promise.all([
          apiService.listModels(),
          apiService.getStrategy(),
        ]);
        setModels(modelsData.models);
        setStrategy(strategyData.strategy);
      } catch (error) {
        console.error('Failed to load initial data:', error);
      }
    };
    loadData();
  }, [setModels, setStrategy]);

  const navigation = [
    { id: 'dashboard' as Page, name: 'Dashboard', icon: Activity },
    { id: 'chat' as Page, name: 'Chat', icon: MessageSquare },
    { id: 'compare' as Page, name: 'Compare', icon: GitCompare },
    { id: 'analytics' as Page, name: 'Analytics', icon: BarChart3 },
    { id: 'settings' as Page, name: 'Settings', icon: Settings },
  ];

  const renderPage = () => {
    switch (currentPage) {
      case 'dashboard':
        return <Dashboard />;
      case 'chat':
        return <Chat />;
      case 'compare':
        return <Compare />;
      case 'analytics':
        return <Analytics />;
      case 'settings':
        return <SettingsPage />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 w-64 bg-card border-r border-border/50">
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="flex items-center gap-3 p-6 border-b border-border/50">
            <Brain className="w-8 h-8 text-primary glow-text" />
            <div>
              <h1 className="text-xl font-bold text-primary">Synapse</h1>
              <p className="text-xs text-muted-foreground">LLM Orchestrator</p>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon;
              const isActive = currentPage === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setCurrentPage(item.id)}
                  className={`
                    w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200
                    ${isActive 
                      ? 'bg-primary/10 text-primary border border-primary/30 glow-border' 
                      : 'hover:bg-accent hover:text-accent-foreground border border-transparent'
                    }
                  `}
                >
                  <Icon className="w-5 h-5" />
                  <span className="font-medium">{item.name}</span>
                </button>
              );
            })}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t border-border/50">
            <div className="text-xs text-muted-foreground">
              <p className="text-primary/80">Multi-model AI orchestration</p>
              <p className="mt-1">v0.1.0</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="pl-64">
        <main className="p-8">
          {renderPage()}
        </main>
      </div>
    </div>
  );
}

export default App;