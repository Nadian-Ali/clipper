import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Mail, ArrowLeft, CheckCircle } from 'lucide-react';

interface EmailCollectionProps {
  onEmailSubmit: (email: string) => void;
  onBack: () => void;
}

export function EmailCollection({ onEmailSubmit, onBack }: EmailCollectionProps) {
  const [email, setEmail] = useState('');
  const [isValid, setIsValid] = useState(false);

  const validateEmail = (email: string) => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  };

  const handleEmailChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setEmail(value);
    setIsValid(validateEmail(value));
  };

  const handleSubmit = () => {
    if (isValid) {
      onEmailSubmit(email);
    }
  };

  return (
    <div className="min-h-screen bg-white p-6">
      <div className="max-w-2xl mx-auto">
        {/* Back Button */}
        <Button
          onClick={onBack}
          variant="outline"
          className="mb-8 border-2 border-black bg-white text-black hover:bg-gray-100"
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          START OVER
        </Button>

        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl lg:text-6xl font-black text-black mb-6">
            ALMOST THERE!
          </h1>
          <div className="bg-green-400 border-4 border-black p-4 inline-block transform -rotate-1">
            <p className="text-black font-black text-xl">
              <CheckCircle className="inline h-6 w-6 mr-2" />
              PROCESSING COMPLETE!
            </p>
          </div>
        </div>

        {/* Email Collection */}
        <div className="bg-yellow-400 border-4 border-black p-8 transform rotate-1">
          <div className="transform -rotate-1">
            <div className="text-center mb-6">
              <Mail className="h-16 w-16 text-black mx-auto mb-4" />
              <h2 className="text-3xl font-black text-black mb-4">
                ENTER YOUR EMAIL
              </h2>
              <p className="text-lg text-black font-medium">
                We need your email to access the video editor and send you your clips
              </p>
            </div>

            <div className="space-y-4">
              <Input
                type="email"
                placeholder="your.email@example.com"
                value={email}
                onChange={handleEmailChange}
                className="w-full border-4 border-black bg-white text-black text-lg p-4"
              />
              
              <Button
                onClick={handleSubmit}
                disabled={!isValid}
                className="w-full bg-red-500 hover:bg-red-600 text-white border-4 border-black text-xl py-6 transform hover:scale-105 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)] disabled:opacity-50 disabled:cursor-not-allowed"
              >
                ACCESS VIDEO EDITOR
              </Button>
            </div>

            <div className="mt-6 text-center">
              <p className="text-sm text-black font-medium">
                ✓ We'll never spam you<br />
                ✓ Your email is only used for this session<br />
                ✓ You can unsubscribe anytime
              </p>
            </div>
          </div>
        </div>

        {/* Benefits */}
        <div className="mt-12 grid md:grid-cols-2 gap-6">
          <div className="bg-blue-400 border-4 border-black p-6 text-center transform -rotate-1">
            <h3 className="font-black text-black mb-2">INSTANT ACCESS</h3>
            <p className="text-black font-medium">Start clipping your video right away</p>
          </div>
          <div className="bg-purple-400 border-4 border-black p-6 text-center transform rotate-1">
            <h3 className="font-black text-black mb-2">GET YOUR CLIPS</h3>
            <p className="text-black font-medium">Download links sent to your email</p>
          </div>
        </div>
      </div>
    </div>
  );
}