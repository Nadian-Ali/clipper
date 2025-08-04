const API_BASE_URL = 'http://localhost:5000';

export { ApiService };

export interface AuthResponse {
  message: string;
  user_id: string;
  session: {
    session_id: string;
    access_token: string;
    refresh_token: string;
    expires_at: string;
  };
}

export interface VideoAnalysisResponse {
  message: string;
  analysis: string; // JSON string from Gemini
  video_info: {
    num_frames: number;
    fps: number;
    duration: number;
    height: number;
    width: number;
  };
}

class ApiService {
  private baseUrl: string;
  private accessToken: string | null = null;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
    this.accessToken = localStorage.getItem('access_token');
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.accessToken) {
      headers.Authorization = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(url, {
      ...options,
      headers,
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  // Auth methods
  async register(email: string, password: string, displayName: string): Promise<AuthResponse> {
    const response = await this.request<AuthResponse>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        email,
        password,
        display_name: displayName,
      }),
    });

    if (response.session?.access_token) {
      this.accessToken = response.session.access_token;
      localStorage.setItem('access_token', response.session.access_token);
    }

    return response;
  }

  async login(email: string, password: string): Promise<AuthResponse> {
    const response = await this.request<AuthResponse>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    if (response.session?.access_token) {
      this.accessToken = response.session.access_token;
      localStorage.setItem('access_token', response.session.access_token);
    }

    return response;
  }

  async logout(): Promise<void> {
    await this.request('/api/auth/logout', { method: 'POST' });
    this.accessToken = null;
    localStorage.removeItem('access_token');
  }

  // Video processing methods
  async uploadVideo(file: File): Promise<VideoAnalysisResponse> {
    const formData = new FormData();
    formData.append('video', file);

    const url = `${this.baseUrl}/api/video/upload`;
    const headers: Record<string, string> = {};
    
    if (this.accessToken) {
      headers.Authorization = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Upload failed: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  // Search methods
  async searchVideoContent(query: string, videoData: any): Promise<{ result: string }> {
    return this.request<{ result: string }>('/api/video/search', {
      method: 'POST',
      body: JSON.stringify({
        query,
        videoData,
      }),
    });
  }
}

export const apiService = new ApiService(API_BASE_URL);