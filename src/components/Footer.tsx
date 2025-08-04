import { Heart, Github, Twitter } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-black text-white border-t-4 border-white">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <div className="grid md:grid-cols-3 gap-8">
          <div>
            <h3 className="text-2xl font-black mb-4">VIDEO CLIPPER</h3>
            <p className="text-gray-300 mb-4">
              The fastest, simplest way to clip videos online. 
              Built with love for creators everywhere.
            </p>
            <div className="flex items-center space-x-2 text-gray-300">
              <span>Made with</span>
              <Heart className="h-4 w-4 text-red-500" />
              <span>by indie developers</span>
            </div>
          </div>
          
          <div>
            <h4 className="font-black text-lg mb-4">QUICK LINKS</h4>
            <ul className="space-y-2 text-gray-300">
              <li><a href="#" className="hover:text-white transition-colors">How it Works</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Features</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Support</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Privacy Policy</a></li>
            </ul>
          </div>
          
          <div>
            <h4 className="font-black text-lg mb-4">CONNECT</h4>
            <div className="flex space-x-4">
              <a 
                href="#" 
                className="bg-white text-black p-3 border-2 border-white hover:bg-gray-200 transition-colors"
              >
                <Github className="h-5 w-5" />
              </a>
              <a 
                href="#" 
                className="bg-blue-500 text-white p-3 border-2 border-white hover:bg-blue-600 transition-colors"
              >
                <Twitter className="h-5 w-5" />
              </a>
            </div>
          </div>
        </div>
        
        <div className="border-t-2 border-gray-700 mt-8 pt-8 text-center">
          <div className="bg-yellow-400 border-4 border-white p-4 inline-block transform -rotate-1">
            <p className="text-black font-black text-lg">
              © 2025 VIDEO CLIPPER - ALL RIGHTS RESERVED
            </p>
          </div>
        </div>
      </div>
    </footer>
  );
}