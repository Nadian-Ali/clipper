import { Search, Brain, Zap, Shield } from "lucide-react";

export function Features() {
  const features = [
    {
      icon: Brain,
      title: "AI SCENE ANALYSIS",
      description: "Our AI automatically analyzes your video and generates detailed scene descriptions you can search through.",
      color: "bg-purple-400",
      rotation: "rotate-1"
    },
    {
      icon: Search,
      title: "TRANSCRIPT SEARCH",
      description: "Search through automatically generated transcripts to find exactly what was said and when.",
      color: "bg-yellow-400",
      rotation: "-rotate-2"
    },
    {
      icon: Zap,
      title: "INSTANT CLIPS",
      description: "Once you find your moment, create perfect clips in seconds. No manual scrubbing required.",
      color: "bg-green-400",
      rotation: "rotate-2"
    },
    {
      icon: Shield,
      title: "100% PRIVATE",
      description: "AI processing happens in the cloud but your data is deleted immediately after analysis. Complete privacy guaranteed.",
      color: "bg-blue-400",
      rotation: "-rotate-1"
    }
  ];

  return (
    <section className="py-16 lg:py-24 bg-white">
      <div className="max-w-6xl mx-auto px-6">
        <div className="text-center mb-16">
          <h2 className="text-5xl lg:text-6xl font-black text-black mb-6">
            WHY VIDEO CLIPPER?
          </h2>
          <div className="bg-purple-400 border-4 border-black p-4 inline-block transform -rotate-1">
            <p className="text-black font-black text-xl">
              FIND ANYTHING IN SECONDS!
            </p>
          </div>
        </div>
        
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
          {features.map((feature, index) => (
            <div 
              key={index} 
              className={`${feature.color} border-4 border-black p-6 transform ${feature.rotation} hover:rotate-0 transition-transform duration-300 shadow-[8px_8px_0px_0px_theme(colors.black)]`}
            >
              <feature.icon className="h-12 w-12 text-black mb-4" />
              <h3 className="text-xl font-black text-black mb-3">
                {feature.title}
              </h3>
              <p className="text-black font-medium">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
        
        <div className="mt-16 text-center">
          <div className="bg-gray-200 border-4 border-black p-8">
            <h3 className="text-3xl font-black text-black mb-4">
              SEARCH EXAMPLES
            </h3>
            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <h4 className="font-black text-black">SCENE DESCRIPTIONS:</h4>
                <div className="space-y-1 text-sm">
                  <div className="bg-yellow-200 border-2 border-black p-2">"Person walking dog"</div>
                  <div className="bg-green-200 border-2 border-black p-2">"Sunset over mountains"</div>
                  <div className="bg-blue-200 border-2 border-black p-2">"Children playing soccer"</div>
                </div>
              </div>
              <div className="space-y-2">
                <h4 className="font-black text-black">TRANSCRIPT SEARCH:</h4>
                <div className="space-y-1 text-sm">
                  <div className="bg-pink-200 border-2 border-black p-2">"Let me show you how"</div>
                  <div className="bg-orange-200 border-2 border-black p-2">"The most important thing"</div>
                  <div className="bg-cyan-200 border-2 border-black p-2">"In conclusion"</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}