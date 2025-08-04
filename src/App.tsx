import { useState } from "react";
import { Header } from "./components/Header";
import { Hero } from "./components/Hero";
import { Features } from "./components/Features";
import { HowItWorks } from "./components/HowItWorks";
import { CTA } from "./components/CTA";
import { Footer } from "./components/Footer";
import { VideoProcessor } from "./components/VideoProcessor";

export default function App() {
  const [currentView, setCurrentView] = useState<'landing' | 'processor'>('landing');

  const handleStartClipping = () => {
    setCurrentView('processor');
  };

  const handleBackToLanding = () => {
    setCurrentView('landing');
  };

  return (
    <div className="min-h-screen bg-white">
      <Header onStartClipping={handleStartClipping} onGoHome={handleBackToLanding} />
      
      {currentView === 'processor' ? (
        <VideoProcessor />
      ) : (
        <main>
          <Hero onStartClipping={handleStartClipping} />
          <div id="features">
            <Features />
          </div>
          <div id="how-it-works">
            <HowItWorks />
          </div>
          <CTA onStartClipping={handleStartClipping} />
        </main>
      )}
      
      {currentView === 'landing' && <Footer />}
    </div>
  );
}