import { useState, useCallback } from 'react';
import { Button } from '../ui/button';
import { Upload, File, X } from 'lucide-react';

interface FileUploadProps {
  onFileUpload: (file: File) => void;
}

export function FileUpload({ onFileUpload }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type.startsWith('video/')) {
        setSelectedFile(file);
      }
    }
  }, []);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.type.startsWith('video/')) {
        setSelectedFile(file);
      }
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="min-h-screen bg-white p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl lg:text-6xl font-black text-black mb-6">
            UPLOAD YOUR VIDEO
          </h1>
          <div className="bg-purple-400 border-4 border-black p-4 inline-block transform -rotate-1">
            <p className="text-black font-black text-xl">
              LET AI FIND YOUR PERFECT CLIPS!
            </p>
          </div>
        </div>

        {/* Upload Area */}
        <div 
          className={`border-4 border-black p-12 bg-gray-100 transition-all duration-300 ${
            dragActive ? 'bg-yellow-200 transform scale-105' : ''
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <div className="text-center">
            <Upload className="h-24 w-24 text-black mx-auto mb-6" />
            <h3 className="text-3xl font-black text-black mb-4">
              DROP YOUR VIDEO HERE
            </h3>
            <p className="text-lg text-gray-700 mb-6">
              Or click to browse and select a video file
            </p>
            
            <input
              type="file"
              accept="video/*"
              onChange={handleFileSelect}
              className="hidden"
              id="video-upload"
            />
            <label htmlFor="video-upload">
              <Button 
                className="bg-red-500 hover:bg-red-600 text-white border-4 border-black text-lg px-8 py-4 transform hover:translate-x-1 hover:translate-y-1 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)] cursor-pointer"
                asChild
              >
                <span>
                  <File className="mr-2 h-5 w-5" />
                  BROWSE FILES
                </span>
              </Button>
            </label>
          </div>
        </div>

        {/* Selected File */}
        {selectedFile && (
          <div className="mt-8 bg-green-400 border-4 border-black p-6">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="text-xl font-black text-black mb-2">
                  SELECTED FILE:
                </h4>
                <p className="text-black font-medium">
                  {selectedFile.name}
                </p>
                <p className="text-black font-medium">
                  {formatFileSize(selectedFile.size)}
                </p>
              </div>
              <div className="flex items-center space-x-4">
                <Button
                  onClick={() => setSelectedFile(null)}
                  variant="outline"
                  className="border-2 border-black bg-white text-black hover:bg-gray-100"
                >
                  <X className="h-4 w-4" />
                </Button>
                <Button 
                  onClick={() => onFileUpload(selectedFile)}
                  className="bg-yellow-400 hover:bg-yellow-500 text-black border-3 border-black font-black transform hover:translate-x-1 hover:translate-y-1 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)]"
                >
                  START PROCESSING
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Supported Formats */}
        <div className="mt-12 text-center">
          <div className="bg-blue-400 border-4 border-black p-6">
            <h4 className="text-xl font-black text-black mb-4">
              SUPPORTED FORMATS
            </h4>
            <div className="flex flex-wrap justify-center gap-3">
              {['MP4', 'AVI', 'MOV', 'WMV', 'MKV', 'WEBM'].map((format) => (
                <span 
                  key={format}
                  className="bg-white border-2 border-black px-3 py-1 font-black text-black text-sm"
                >
                  {format}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}