import { useState, useRef, useEffect } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import { Slider } from '../ui/slider';
import { 
  Play, 
  Pause, 
  Download, 
  Search, 
  ArrowLeft, 
  Scissors,
  Clock
} from 'lucide-react';
import { apiService } from '../../services/api';

interface VideoEditorProps {
  videoFile: File;
  processingData: {
    sceneDescriptions: Array<{ timestamp: number; description: string }>;
    transcript: Array<{ timestamp: number; text: string }>;
    duration: number;
  };
  onBack: () => void;
}

export function VideoEditor({ videoFile, processingData, onBack }: VideoEditorProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const timelineRef = useRef<HTMLDivElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [clipStart, setClipStart] = useState(0);
  const [clipEnd, setClipEnd] = useState(0);
  const [searchQuery, setSearchQuery] = useState('');
  const [aiSearchQuery, setAiSearchQuery] = useState('');
  const [enableRealTimeFilter, setEnableRealTimeFilter] = useState(true);
  const [activeTab, setActiveTab] = useState('scenes');
  const [videoUrl, setVideoUrl] = useState<string>('');
  const [isDragging, setIsDragging] = useState<'start' | 'end' | null>(null);
  const [searchResult, setSearchResult] = useState<string>('');
  const [isSearching, setIsSearching] = useState(false);

  useEffect(() => {
    const url = URL.createObjectURL(videoFile);
    setVideoUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [videoFile]);

  useEffect(() => {
    const video = videoRef.current;
    if (video) {
      const updateTime = () => setCurrentTime(video.currentTime);
      const updateDuration = () => {
        setDuration(video.duration);
        setClipEnd(video.duration);
      };
      
      video.addEventListener('timeupdate', updateTime);
      video.addEventListener('loadedmetadata', updateDuration);
      
      return () => {
        video.removeEventListener('timeupdate', updateTime);
        video.removeEventListener('loadedmetadata', updateDuration);
      };
    }
  }, [videoUrl]);

  const togglePlay = () => {
    const video = videoRef.current;
    if (video) {
      if (isPlaying) {
        video.pause();
      } else {
        video.play();
      }
      setIsPlaying(!isPlaying);
    }
  };

  const seekTo = (time: number) => {
    const video = videoRef.current;
    if (video) {
      video.currentTime = time;
      setCurrentTime(time);
    }
  };

  const formatTime = (time: number) => {
    const minutes = Math.floor(time / 60);
    const seconds = Math.floor(time % 60);
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  const filteredScenes = enableRealTimeFilter 
    ? processingData.sceneDescriptions.filter(scene =>
        scene.description.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : processingData.sceneDescriptions;

  const filteredTranscript = enableRealTimeFilter
    ? processingData.transcript.filter(item =>
        item.text.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : processingData.transcript;

  const handleCreateClip = () => {
    const clipDuration = clipEnd - clipStart;
    alert(`Clip created! Duration: ${formatTime(clipDuration)}\nFrom: ${formatTime(clipStart)} to ${formatTime(clipEnd)}`);
  };

  const handleSearch = async (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && aiSearchQuery.trim()) {
      setIsSearching(true);
      setSearchResult('');
      
      try {
        const result = await apiService.searchVideoContent(aiSearchQuery.trim(), processingData);
        setSearchResult(result.result);
      } catch (error) {
        console.error('Search error:', error);
        setSearchResult('Search failed. Please try again.');
      } finally {
        setIsSearching(false);
      }
    }
  };

  const clearSearch = () => {
    setSearchQuery('');
    setAiSearchQuery('');
    setSearchResult('');
  };

  const handleTimelineClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (timelineRef.current && !isDragging) {
      const rect = timelineRef.current.getBoundingClientRect();
      const clickX = e.clientX - rect.left;
      const percentage = clickX / rect.width;
      const time = percentage * duration;
      seekTo(Math.max(0, Math.min(duration, time)));
    }
  };

  const handleClipHandleMouseDown = (type: 'start' | 'end') => (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(type);
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (isDragging && timelineRef.current) {
      const rect = timelineRef.current.getBoundingClientRect();
      const mouseX = e.clientX - rect.left;
      const percentage = Math.max(0, Math.min(1, mouseX / rect.width));
      const time = percentage * duration;

      if (isDragging === 'start') {
        setClipStart(Math.max(0, Math.min(time, clipEnd - 0.1)));
      } else if (isDragging === 'end') {
        setClipEnd(Math.max(clipStart + 0.1, Math.min(time, duration)));
      }
    }
  };

  const handleMouseUp = () => {
    setIsDragging(null);
  };

  const getTimelineMarkers = () => {
    const markers: JSX.Element[] = [];
    
    // Add scene markers only
    processingData.sceneDescriptions.forEach((scene, index) => {
      const percentage = (scene.timestamp / duration) * 100;
      // Clamp percentage to ensure markers stay within timeline bounds
      // Account for marker width (4px) by limiting to 99.5% max
      const clampedPercentage = Math.max(0, Math.min(99.5, percentage));
      markers.push(
        <div
          key={`scene-${index}`}
          className="absolute top-0 w-1 h-full bg-green-500 opacity-75 z-10"
          style={{ left: `${clampedPercentage}%` }}
          title={`Scene: ${scene.description}`}
        />
      );
    });

    return markers;
  };

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <div className="bg-white border-b-4 border-black p-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button
              onClick={onBack}
              variant="outline"
              className="border-2 border-black bg-white text-black hover:bg-gray-100"
            >
              <ArrowLeft className="h-4 w-4 mr-2" />
              BACK
            </Button>
            <h1 className="text-2xl font-black text-black">
              VIDEO EDITOR
            </h1>
          </div>
          

        </div>
      </div>

      <div className="max-w-7xl mx-auto p-6">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Video Player Section */}
          <div className="lg:col-span-2 space-y-6">
            {/* Video Player */}
            <div className="bg-black border-4 border-black">
              <video
                ref={videoRef}
                src={videoUrl}
                className="w-full aspect-video"
                onPlay={() => setIsPlaying(true)}
                onPause={() => setIsPlaying(false)}
              />
            </div>

            {/* Combined Timeline and Clip Selection */}
            <div className="bg-gray-100 border-4 border-black p-6">
              <div className="flex items-center justify-between mb-4">
                <Button
                  onClick={togglePlay}
                  className="bg-yellow-400 hover:bg-yellow-500 text-black border-2 border-black"
                >
                  {isPlaying ? <Pause className="h-5 w-5" /> : <Play className="h-5 w-5" />}
                </Button>
                
                <div className="text-black font-black">
                  {formatTime(currentTime)} / {formatTime(duration)}
                </div>
              </div>

              {/* Combined Timeline */}
              <div className="space-y-6">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-black text-black">
                      TIMELINE & CLIP SELECTION
                    </label>
                    <div className="flex items-center space-x-4 text-xs font-black text-black">
                      <div className="flex items-center space-x-1">
                        <div className="w-3 h-3 bg-green-500"></div>
                        <span>SCENES</span>
                      </div>
                    </div>
                  </div>

                  {/* Interactive Timeline */}
                  <div 
                    ref={timelineRef}
                    className="relative h-16 bg-white border-2 border-black cursor-pointer select-none"
                    onClick={handleTimelineClick}
                    onMouseMove={handleMouseMove}
                    onMouseUp={handleMouseUp}
                    onMouseLeave={handleMouseUp}
                  >
                    {/* Background timeline */}
                    <div className="absolute inset-0 bg-gradient-to-r from-gray-200 to-gray-300"></div>
                    
                    {/* Content markers */}
                    {getTimelineMarkers()}
                    
                    {/* Clip selection overlay */}
                    <div 
                      className="absolute top-0 h-full bg-yellow-400 opacity-50 border-l-2 border-r-2 border-black"
                      style={{
                        left: `${(clipStart / duration) * 100}%`,
                        width: `${((clipEnd - clipStart) / duration) * 100}%`
                      }}
                    />
                    
                    {/* Current time indicator */}
                    <div 
                      className="absolute z-20 pointer-events-none"
                      style={{ 
                        left: `${(currentTime / duration) * 100}%`,
                        top: '-2px',
                        height: 'calc(100% + 10px)'
                      }}
                    >
                      {/* Triangle indicator at top */}
                      <div className="absolute top-0 left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-4 border-r-4 border-b-4 border-transparent border-b-red-500"></div>
                      
                      {/* Vertical line from triangle to bottom of timeline */}
                      <div className="absolute top-2 left-1/2 transform -translate-x-1/2 w-2 bg-red-500 border-l border-r border-black" style={{ height: 'calc(100% - 2px)' }}></div>
                    </div>
                    
                    {/* Clip start handle */}
                    <div 
                      className="absolute top-0 w-4 h-full bg-yellow-600 cursor-ew-resize z-30 hover:bg-yellow-700 border-r-2 border-black"
                      style={{ left: `${(clipStart / duration) * 100}%` }}
                      onMouseDown={handleClipHandleMouseDown('start')}
                      title="Drag to adjust clip start"
                    >
                      <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-1 h-8 bg-black"></div>
                    </div>
                    
                    {/* Clip end handle */}
                    <div 
                      className="absolute top-0 w-4 h-full bg-yellow-600 cursor-ew-resize z-30 hover:bg-yellow-700 border-l-2 border-black"
                      style={{ left: `${(clipEnd / duration) * 100}%`, marginLeft: '-16px' }}
                      onMouseDown={handleClipHandleMouseDown('end')}
                      title="Drag to adjust clip end"
                    >
                      <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-1 h-8 bg-black"></div>
                    </div>
                  </div>

                  {/* Time indicators */}
                  <div className="relative flex justify-between text-xs font-black text-black mt-2">
                    <span>0:00</span>
                    <span>{formatTime(duration)}</span>
                    
                    {/* Current time display box */}
                    <div 
                      className="absolute -top-4 transform -translate-x-1/2 bg-red-500 text-white text-xs font-black px-2 py-1 border-2 border-black whitespace-nowrap z-30"
                      style={{ left: `${(currentTime / duration) * 100}%` }}
                    >
                      {formatTime(currentTime)}
                    </div>
                  </div>
                </div>

                {/* Clip info */}
                <div className="bg-green-400 border-2 border-black p-4 transform rotate-0.5">
                  <div className="transform -rotate-0.5 text-center space-y-4">
                    <h3 className="text-lg font-black text-black flex items-center justify-center">
                      <Scissors className="h-5 w-5 mr-2" />
                      SELECTED CLIP
                    </h3>
                    <div className="grid grid-cols-3 gap-4 text-sm font-black text-black">
                      <div>
                        <div className="text-xs opacity-75">START</div>
                        <div>{formatTime(clipStart)}</div>
                      </div>
                      <div>
                        <div className="text-xs opacity-75">DURATION</div>
                        <div className="flex items-center justify-center">
                          <Clock className="h-3 w-3 mr-1" />
                          {formatTime(clipEnd - clipStart)}
                        </div>
                      </div>
                      <div>
                        <div className="text-xs opacity-75">END</div>
                        <div>{formatTime(clipEnd)}</div>
                      </div>
                    </div>
                    <Button
                      onClick={handleCreateClip}
                      className="bg-red-500 hover:bg-red-600 text-white border-4 border-black font-black transform hover:translate-x-1 hover:translate-y-1 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)]"
                    >
                      <Download className="mr-2 h-5 w-5" />
                      CREATE CLIP
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Search Panel */}
          <div className="bg-blue-400 border-4 border-black p-6 z-50 relative">
            <div>
              <h2 className="text-2xl font-black text-black mb-6">
                <Search className="inline h-6 w-6 mr-2" />
                SEARCH CONTENT
              </h2>

              {/* Real-time Filter Toggle */}
              <div className="mb-4 flex items-center justify-between">
                <label className="text-sm font-black text-black flex items-center">
                  <input
                    type="checkbox"
                    checked={enableRealTimeFilter}
                    onChange={(e) => setEnableRealTimeFilter(e.target.checked)}
                    className="mr-2 h-4 w-4"
                  />
                  Real-time Filter
                </label>
                <button
                  onClick={clearSearch}
                  className="text-xs bg-red-500 hover:bg-red-600 text-white px-3 py-1 border-2 border-black font-black"
                >
                  CLEAR ALL
                </button>
              </div>

              {/* Real-time Filter Input */}
              <div className="mb-4">
                <Input
                  placeholder="Filter scenes/transcript in real-time..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full border-2 border-black bg-white text-black"
                  disabled={!enableRealTimeFilter}
                />
              </div>

              {/* AI Search Input */}
              <div className="mb-4">
                <Input
                  placeholder="AI Search - Press Enter to search..."
                  value={aiSearchQuery}
                  onChange={(e) => setAiSearchQuery(e.target.value)}
                  onKeyPress={handleSearch}
                  className="w-full border-2 border-black bg-white text-black"
                />
              </div>

              {/* Search Result */}
              {isSearching && (
                <div className="mb-4 p-3 bg-yellow-100 border-2 border-black text-center">
                  <span className="text-sm font-black text-black">Searching...</span>
                </div>
              )}
              
              {searchResult && !isSearching && (
                <div className="mb-4 p-3 bg-white border-2 border-black">
                  <div className="text-sm font-black text-black mb-2">SEARCH RESULT:</div>
                  <div className="text-sm text-black">{searchResult}</div>
                </div>
              )}

              {/* Tabs */}
              <Tabs value={activeTab} onValueChange={setActiveTab}>
                <TabsList className="grid w-full grid-cols-2 border-2 border-black bg-white p-0 h-auto rounded-none">
                  <TabsTrigger value="scenes" className="font-black rounded-none border-r border-black data-[state=active]:bg-yellow-400 data-[state=active]:text-black h-10 flex-1">
                    SCENES {!enableRealTimeFilter && <span className="text-xs text-gray-500">(ALL)</span>}
                  </TabsTrigger>
                  <TabsTrigger value="transcript" className="font-black rounded-none data-[state=active]:bg-yellow-400 data-[state=active]:text-black h-10 flex-1">
                    TRANSCRIPT {!enableRealTimeFilter && <span className="text-xs text-gray-500">(ALL)</span>}
                  </TabsTrigger>
                </TabsList>

                <TabsContent value="scenes" className="space-y-3 mt-4">
                  <div className="max-h-96 overflow-y-auto space-y-2">
                    {filteredScenes.map((scene, index) => (
                      <div
                        key={index}
                        onClick={() => seekTo(scene.timestamp)}
                        className="bg-white border-2 border-black p-3 cursor-pointer hover:bg-yellow-100 transition-colors"
                      >
                        <div className="flex justify-between items-start mb-2">
                          <span className="text-xs font-black text-gray-600">
                            {formatTime(scene.timestamp)}
                          </span>
                        </div>
                        <p className="text-sm text-black font-medium">
                          {scene.description}
                        </p>
                      </div>
                    ))}
                  </div>
                </TabsContent>

                <TabsContent value="transcript" className="space-y-3 mt-4">
                  <div className="max-h-96 overflow-y-auto space-y-2">
                    {filteredTranscript.map((item, index) => (
                      <div
                        key={index}
                        onClick={() => seekTo(item.timestamp)}
                        className="bg-white border-2 border-black p-3 cursor-pointer hover:bg-yellow-100 transition-colors"
                      >
                        <div className="flex justify-between items-start mb-2">
                          <span className="text-xs font-black text-gray-600">
                            {formatTime(item.timestamp)}
                          </span>
                        </div>
                        <p className="text-sm text-black font-medium">
                          "{item.text}"
                        </p>
                      </div>
                    ))}
                  </div>
                </TabsContent>
              </Tabs>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}