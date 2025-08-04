import { useState, useEffect } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Progress } from '../ui/progress';
import { Brain, Clock, Mail, CheckCircle, X, ArrowLeft } from 'lucide-react';
import { apiService } from '../../services/api';

interface ProcessingViewProps {
  videoFile: File;
  onProcessingComplete: (data: any) => void;
  onEmailSubmit: (email: string) => void;
  userEmail: string;
  onCancel: () => void;
}

export function ProcessingView({ 
  videoFile, 
  onProcessingComplete, 
  onEmailSubmit, 
  userEmail,
  onCancel
}: ProcessingViewProps) {
  const [progress, setProgress] = useState(0);
  const [emailInput, setEmailInput] = useState(userEmail);
  const [emailSubmitted, setEmailSubmitted] = useState(!!userEmail);
  const [estimatedTime, setEstimatedTime] = useState(0);
  const [timeRemaining, setTimeRemaining] = useState(0);
  const [error, setError] = useState<string | null>(null);

  // Calculate estimated processing time (90 seconds per 30 seconds of video)
  useEffect(() => {
    const estimateVideoLength = () => {
      // Create a video element to get duration
      const video = document.createElement('video');
      const url = URL.createObjectURL(videoFile);
      video.src = url;
      video.onloadedmetadata = () => {
        const durationInSeconds = video.duration;
        const processingTime = Math.ceil((durationInSeconds / 30) * 90); // 90 seconds per 30 seconds
        setEstimatedTime(processingTime);
        setTimeRemaining(processingTime);
        URL.revokeObjectURL(url);
      };
    };

    estimateVideoLength();
  }, [videoFile]);

  // Real processing with API
  useEffect(() => {
    if (estimatedTime === 0) return;

    const handleRealProcessing = async () => {
      try {
        setProgress(95); // Show we're almost done
        setTimeRemaining(5);
        
        const result = await apiService.uploadVideo(videoFile);
        
        // Parse the Gemini analysis result
        const analysis = JSON.parse(result.analysis);
        
        // Transform to your frontend format
        const processingData = {
          sceneDescriptions: analysis.segments.map((segment: any) => ({
            timestamp: segment.start,
            description: segment.description,
            tags: segment.tags || [],
            emotion: segment.emotion || [],
            highlight: segment.highlight || false
          })),
          transcript: analysis.transcript || [], // Use transcript from AI response
          duration: result.video_info.duration
        };
        
        setProgress(100);
        setTimeRemaining(0);
        
        setTimeout(() => {
          onProcessingComplete(processingData);
        }, 500);
        
      } catch (error) {
        console.error('Video processing failed:', error);
        setError('Video processing failed. Please try again.');
        setProgress(0);
        setTimeRemaining(0);
      }
    };

    // Start real processing after a short delay to show progress
    const timer = setTimeout(() => {
      handleRealProcessing();
    }, 2000); // Give user time to see the progress

    return () => clearTimeout(timer);
  }, [estimatedTime, onProcessingComplete, videoFile]);

  const handleSkipToEditor = async () => {
    try {
      setError(null);
      const result = await apiService.uploadVideo(videoFile);
      
      // Parse the Gemini analysis result
      const analysis = JSON.parse(result.analysis);
      
      // Transform to your frontend format
      const processingData = {
        sceneDescriptions: analysis.segments.map((segment: any) => ({
          timestamp: segment.start,
          description: segment.description,
          tags: segment.tags || [],
          emotion: segment.emotion || [],
          highlight: segment.highlight || false
        })),
        transcript: analysis.transcript || [], // Use transcript from AI response
        duration: result.video_info.duration
      };
      
      onProcessingComplete(processingData);
    } catch (error) {
      console.error('Video processing failed:', error);
      setError('Video processing failed. Please try again.');
    }
  };

  const handleEmailSubmit = () => {
    if (emailInput.trim()) {
      onEmailSubmit(emailInput.trim());
      setEmailSubmitted(true);
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="min-h-screen bg-white p-6">
      <div className="max-w-4xl mx-auto">
        {/* Cancel Button */}
        <div className="mb-8">
          <Button
            onClick={onCancel}
            variant="outline"
            className="border-2 border-black bg-white text-black hover:bg-gray-100"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            CANCEL & GO BACK
          </Button>
        </div>

        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl lg:text-6xl font-black text-black mb-6">
            AI ANALYZING YOUR VIDEO
          </h1>
          <div className="bg-purple-400 border-4 border-black p-4 inline-block transform -rotate-1">
            <p className="text-black font-black text-xl">
              <Brain className="inline h-6 w-6 mr-2" />
              CREATING SEARCHABLE CONTENT!
            </p>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-400 border-4 border-black p-4 mb-8">
            <p className="text-black font-black">Error: {error}</p>
          </div>
        )}

        {/* Video Info */}
        <div className="bg-blue-400 border-4 border-black p-6 mb-8">
          <h3 className="text-2xl font-black text-black mb-2">
            PROCESSING: {videoFile.name}
          </h3>
          <p className="text-black font-medium">
            File size: {(videoFile.size / (1024 * 1024)).toFixed(2)} MB
          </p>
        </div>

        {/* Progress Bar */}
        <div className="bg-white border-4 border-black p-8 mb-8">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-2xl font-black text-black">
              PROGRESS: {Math.round(progress)}%
            </h3>
            <div className="flex items-center space-x-4">
              <div className="flex items-center text-black font-black">
                <Clock className="h-5 w-5 mr-2" />
                {timeRemaining > 0 ? formatTime(timeRemaining) : "ALMOST DONE!"}
              </div>
              <Button
                onClick={onCancel}
                variant="outline"
                size="sm"
                className="border-2 border-black bg-white text-black hover:bg-gray-100"
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
          </div>
          
          <Progress 
            value={progress} 
            className="h-6 border-2 border-black"
          />
          
          <div className="mt-4 text-center">
            <p className="text-lg text-gray-700">
              AI is analyzing scenes and generating transcripts...
            </p>
          </div>
        </div>

        {/* Email Notification */}
        <div className="bg-yellow-400 border-4 border-black p-6 transform -rotate-1">
          <h3 className="text-xl font-black text-black mb-4">
            <Mail className="inline h-6 w-6 mr-2" />
            GET NOTIFIED WHEN READY
          </h3>
          
          {!emailSubmitted ? (
            <div className="flex gap-4">
              <Input
                type="email"
                placeholder="Enter your email address"
                value={emailInput}
                onChange={(e) => setEmailInput(e.target.value)}
                className="flex-1 border-2 border-black bg-white text-black"
              />
              <Button
                onClick={handleEmailSubmit}
                className="bg-green-500 hover:bg-green-600 text-white border-2 border-black font-black"
              >
                NOTIFY ME
              </Button>
            </div>
          ) : (
            <div className="flex items-center text-black">
              <CheckCircle className="h-5 w-5 mr-2 text-green-600" />
              <span className="font-black">
                We'll email you at: {emailInput || userEmail}
              </span>
            </div>
          )}
          
          <p className="text-sm text-black mt-2 font-medium">
            Optional: Get notified when processing is complete so you can leave this page
          </p>
        </div>

        {/* Processing Steps */}
        <div className="mt-12 grid md:grid-cols-3 gap-6">
          <div className="bg-green-400 border-4 border-black p-4 text-center">
            <h4 className="font-black text-black mb-2">STEP 1</h4>
            <p className="text-black font-medium">Analyzing video scenes</p>
          </div>
          <div className="bg-cyan-400 border-4 border-black p-4 text-center">
            <h4 className="font-black text-black mb-2">STEP 2</h4>
            <p className="text-black font-medium">Generating transcripts</p>
          </div>
          <div 
            className="bg-pink-400 border-4 border-black p-4 text-center cursor-pointer hover:bg-pink-500 transition-colors transform hover:scale-105"
            onClick={handleSkipToEditor}
          >
            <h4 className="font-black text-black mb-2">STEP 3</h4>
            <p className="text-black font-medium">Creating search index</p>
            <p className="text-xs text-black font-black mt-2 opacity-75">
              ← CLICK TO SKIP (TESTING)
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}