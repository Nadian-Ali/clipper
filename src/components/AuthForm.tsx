import { useState } from 'react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { apiService } from '../services/api';

interface AuthFormProps {
  onAuthSuccess: () => void;
}

export function AuthForm({ onAuthSuccess }: AuthFormProps) {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      if (isLogin) {
        await apiService.login(email, password);
      } else {
        await apiService.register(email, password, displayName);
      }
      onAuthSuccess();
    } catch (error: any) {
      setError(error.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-white p-6">
      <div className="max-w-md mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-black text-black mb-4">
            {isLogin ? 'LOGIN' : 'REGISTER'}
          </h1>
          <p className="text-black font-medium">
            {isLogin ? 'Welcome back!' : 'Create your account'}
          </p>
        </div>

        <div className="bg-yellow-400 border-4 border-black p-6">
          {error && (
            <div className="bg-red-400 border-2 border-black p-3 mb-4">
              <p className="text-black font-black">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {!isLogin && (
              <div>
                <label className="block text-black font-black mb-2">
                  DISPLAY NAME
                </label>
                <Input
                  type="text"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  required={!isLogin}
                  className="border-2 border-black bg-white text-black"
                />
              </div>
            )}

            <div>
              <label className="block text-black font-black mb-2">
                EMAIL
              </label>
              <Input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="border-2 border-black bg-white text-black"
              />
            </div>

            <div>
              <label className="block text-black font-black mb-2">
                PASSWORD
              </label>
              <Input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="border-2 border-black bg-white text-black"
              />
            </div>

            <Button
              type="submit"
              disabled={loading}
              className="w-full bg-red-500 hover:bg-red-600 text-white border-4 border-black font-black py-4 transform hover:translate-x-1 hover:translate-y-1 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)] disabled:opacity-50"
            >
              {loading ? 'PROCESSING...' : (isLogin ? 'LOGIN' : 'REGISTER')}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <button
              onClick={() => setIsLogin(!isLogin)}
              className="text-black font-black underline hover:no-underline"
            >
              {isLogin ? 'Need an account? Register' : 'Have an account? Login'}
            </button>
          </div>

          <div className="mt-4 text-center">
            <button
              onClick={() => {
                // Mock auth for testing
                localStorage.setItem('access_token', 'mock-token-for-testing');
                onAuthSuccess();
              }}
              className="text-black font-medium underline hover:no-underline text-sm"
            >
              Continue with mock auth (testing)
            </button>
          </div>
        </div>
      </div>
    </div>
  );
} 