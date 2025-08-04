import { Button } from "./ui/button";
import { Search, Sparkles } from "lucide-react";

interface HeroProps {
  onStartClipping: () => void;
}

export function Hero({ onStartClipping }: HeroProps) {
  return (
    <section className="relative bg-background border-b-4 border-foreground">
      <div className="max-w-6xl mx-auto px-6 py-16 lg:py-24">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="space-y-8">
            <div className="space-y-4">
              <h1 className="text-6xl lg:text-7xl font-black tracking-tight text-foreground">
                FIND &<br />
                <span className="bg-yellow-400 text-black px-2 transform -rotate-1 inline-block">
                  CLIP
                </span><br />
                WITH AI
              </h1>
              <p className="text-xl text-muted-foreground max-w-lg">
                Search through your videos using AI-generated scene descriptions and transcripts. 
                Find the perfect moment instantly, then clip it in seconds.
              </p>
            </div>
            
            <div className="flex flex-col sm:flex-row gap-4">
              <Button 
                size="lg" 
                onClick={onStartClipping}
                className="bg-red-500 hover:bg-red-600 text-white border-4 border-black text-lg px-8 py-6 transform hover:translate-x-1 hover:translate-y-1 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)]"
              >
                <Search className="mr-2 h-5 w-5" />
                SEARCH & CLIP
              </Button>

            </div>
            
            <div className="bg-green-400 border-4 border-black p-4 transform rotate-1">
              <p className="text-black font-black text-lg">
                ✓ AI SCENE ANALYSIS      ✓ TRANSCRIPT SEARCH<br />
                ✓ INSTANT CLIPS
              </p>
            </div>
          </div>
          
          <div className="relative">
            <div className="bg-blue-500 border-4 border-black p-8 transform -rotate-2">
              <div className="bg-white border-4 border-black p-6">
                <div className="aspect-video bg-gray-200 border-2 border-black flex items-center justify-center mb-4">
                  <Search className="h-16 w-16 text-gray-600" />
                </div>
                <div className="space-y-2">
                  <div className="bg-yellow-200 border border-black p-2">
                    <p className="text-xs font-black">"PERSON WALKING DOG"</p>
                  </div>
                  <div className="bg-green-200 border border-black p-2">
                    <p className="text-xs font-black">"AND THEN WE SAW..."</p>
                  </div>
                </div>
              </div>
            </div>
            <div className="absolute -bottom-4 -right-4 bg-yellow-400 border-4 border-black p-3 transform rotate-3">
              <p className="text-black font-black text-sm">AI POWERED!</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}