import { useState, useRef, useEffect } from 'react';
import { FileUpload } from './video-processor/FileUpload';
import { ProcessingView } from './video-processor/ProcessingView';
import { EmailCollection } from './video-processor/EmailCollection';
import { VideoEditor } from './video-processor/VideoEditor';
import { AuthForm } from './AuthForm';
import { apiService } from '../services/api';

export type ProcessingState = 'upload' | 'processing' | 'email-required' | 'editing';

export function VideoProcessor() {
  const [state, setState] = useState<ProcessingState>('upload');
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [userEmail, setUserEmail] = useState<string>('');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [processingData, setProcessingData] = useState<{
    sceneDescriptions: Array<{ timestamp: number; description: string }>;
    transcript: Array<{ timestamp: number; text: string }>;
    duration: number;
  } | null>(null);

  // Check authentication on component mount
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    setIsAuthenticated(!!token);
  }, []);

  const handleFileUpload = (file: File) => {
    setVideoFile(file);
    setState('processing');
  };

  const handleProcessingComplete = (data: any) => {
    setProcessingData(data);
    if (!userEmail) {
      setState('email-required');
    } else {
      setState('editing');
    }
  };

  const handleEmailSubmit = (email: string) => {
    setUserEmail(email);
    setState('editing');
  };

  const handleBackToUpload = () => {
    setState('upload');
    setVideoFile(null);
    setUserEmail('');
    setProcessingData(null);
  };

  // Show authentication required if not authenticated
  if (!isAuthenticated) {
    return (
      <AuthForm onAuthSuccess={() => setIsAuthenticated(true)} />
    );
  }

  return (
    <div className="min-h-screen bg-white">
      {state === 'upload' && (
        <FileUpload onFileUpload={handleFileUpload} />
      )}
      
      {state === 'processing' && videoFile && (
        <ProcessingView 
          videoFile={videoFile}
          onProcessingComplete={handleProcessingComplete}
          onEmailSubmit={setUserEmail}
          userEmail={userEmail}
          onCancel={handleBackToUpload}
        />
      )}
      
      {state === 'email-required' && (
        <EmailCollection 
          onEmailSubmit={handleEmailSubmit}
          onBack={handleBackToUpload}
        />
      )}
      
      {state === 'editing' && videoFile && processingData && (
        <VideoEditor 
          videoFile={videoFile}
          processingData={processingData}
          onBack={handleBackToUpload}
        />
      )}
    </div>
  );
}