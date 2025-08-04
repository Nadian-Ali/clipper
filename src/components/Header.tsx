import { Button } from "./ui/button";
import { Brain, Menu } from "lucide-react";

interface HeaderProps {
  onStartClipping: () => void;
  onGoHome: () => void;
}

export function Header({ onStartClipping, onGoHome }: HeaderProps) {
  return (
    <header className="bg-white border-b-4 border-black sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          <div 
            className="flex items-center space-x-3 cursor-pointer hover:opacity-80 transition-opacity"
            onClick={onGoHome}
          >
            <div className="bg-red-500 border-3 border-black p-2">
              <Brain className="h-6 w-6 text-white" />
            </div>
            <h1 className="text-2xl font-black text-black">
              VIDEO CLIPPER
            </h1>
          </div>
          
          <nav className="hidden md:flex items-center space-x-8">
            <a 
              href="#features" 
              className="font-black text-black hover:text-red-500 transition-colors text-lg"
            >
              AI FEATURES
            </a>
            <a 
              href="#how-it-works" 
              className="font-black text-black hover:text-red-500 transition-colors text-lg"
            >
              HOW IT WORKS
            </a>
            <Button 
              onClick={onStartClipping}
              className="bg-yellow-400 hover:bg-yellow-500 text-black border-3 border-black font-black transform hover:translate-x-1 hover:translate-y-1 transition-transform shadow-[4px_4px_0px_0px_theme(colors.black)]"
            >
              TRY AI SEARCH
            </Button>
          </nav>
          
          <Button 
            variant="outline" 
            size="sm" 
            className="md:hidden border-3 border-black"
          >
            <Menu className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </header>
  );
}