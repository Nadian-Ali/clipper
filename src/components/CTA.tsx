import { Button } from "./ui/button";
import { Brain, ArrowRight } from "lucide-react";

interface CTAProps {
  onStartClipping: () => void;
}

export function CTA({ onStartClipping }: CTAProps) {
  return (
    <section className="py-16 lg:py-24 bg-gradient-to-r from-purple-500 to-pink-500">
      
      <div className="max-w-4xl mx-auto px-6 text-center">
        <div className="bg-white border-8 border-black p-12 transform -rotate-1 shadow-[16px_16px_0px_0px_theme(colors.black)]">
          <div className="transform rotate-1">
            <h2 className="text-4xl lg:text-6xl font-black text-black mb-6">
              SEARCH. FIND. CLIP.
            </h2>
            <p className="text-xl text-gray-700 mb-8 max-w-2xl mx-auto">
              Stop scrubbing through hours of footage. Let AI find the perfect moments for you. 
              Search through scenes and transcripts like magic.
            </p>
            
            <div className="space-y-6">
              <Button 
                size="lg"
                onClick={onStartClipping}
                className="bg-red-500 hover:bg-red-600 text-white border-4 border-black text-2xl px-12 py-8 transform hover:scale-105 transition-transform shadow-[8px_8px_0px_0px_theme(colors.black)]"
              >
                <Brain className="mr-3 h-6 w-6" />
                TRY AI SEARCH
                <ArrowRight className="ml-3 h-6 w-6" />
              </Button>
              
              <div className="flex justify-center items-center space-x-8 text-black font-black">
                <div className="flex items-center">
                  <span className="text-green-600 text-2xl mr-2">✓</span>
                  AI POWERED
                </div>
                <div className="flex items-center">
                  <span className="text-green-600 text-2xl mr-2">✓</span>
                  NO SIGN UP
                </div>
                <div className="flex items-center">
                  <span className="text-green-600 text-2xl mr-2">✓</span>
                  100% FREE
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="mt-12 flex flex-wrap justify-center gap-4">
          <div className="bg-yellow-400 border-4 border-black px-6 py-3 transform rotate-2">
            <p className="text-black font-black">🧠 AI SCENE ANALYSIS</p>
          </div>
          <div className="bg-green-400 border-4 border-black px-6 py-3 transform -rotate-1">
            <p className="text-black font-black">🎯 INSTANT SEARCH</p>
          </div>
          <div className="bg-blue-400 border-4 border-black px-6 py-3 transform rotate-1">
            <p className="text-black font-black">⚡ LIGHTNING FAST</p>
          </div>
        </div>
      </div>
    </section>
  );
}