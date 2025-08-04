import { Upload, Search, Scissors } from "lucide-react";

export function HowItWorks() {
  const steps = [
    {
      number: "01",
      icon: Upload,
      title: "UPLOAD & ANALYZE",
      description: "Upload your video and let our AI automatically generate scene descriptions and transcripts.",
      color: "bg-pink-400"
    },
    {
      number: "02", 
      icon: Search,
      title: "SEARCH & FIND",
      description: "Search through AI-generated descriptions or transcripts to find exactly the moment you need.",
      color: "bg-cyan-400"
    },
    {
      number: "03",
      icon: Scissors,
      title: "CLIP & DOWNLOAD",
      description: "Select your perfect moment and instantly create a clip. Download in seconds, no rendering wait.",
      color: "bg-lime-400"
    }
  ];

  return (
    <section className="py-16 lg:py-24 bg-black text-white">
      <div className="max-w-6xl mx-auto px-6">
        <div className="text-center mb-16">
          <h2 className="text-5xl lg:text-6xl font-black mb-6">
            HOW IT WORKS
          </h2>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            From upload to final clip in three AI-powered steps
          </p>
        </div>
        
        <div className="grid md:grid-cols-3 gap-8">
          {steps.map((step, index) => (
            <div key={index} className="text-center">
              <div className={`${step.color} border-4 border-white p-8 mb-6 transform hover:scale-105 transition-transform`}>
                <div className="text-6xl font-black text-black mb-4">
                  {step.number}
                </div>
                <step.icon className="h-16 w-16 text-black mx-auto" />
              </div>
              <h3 className="text-2xl font-black mb-4">
                {step.title}
              </h3>
              <p className="text-gray-300 text-lg">
                {step.description}
              </p>
            </div>
          ))}
        </div>
        
        <div className="mt-16 text-center space-y-4">
          <div className="bg-orange-400 border-4 border-white p-6 inline-block transform -rotate-1">
            <p className="text-black font-black text-2xl">
              FIND ANY MOMENT INSTANTLY!
            </p>
          </div>

        </div>
      </div>
    </section>
  );
}