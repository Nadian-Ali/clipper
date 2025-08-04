# Video Clipper Neo-brutalist Design System

## Brand Identity
- **Logo**: Red brain icon + "VIDEO CLIPPER" text in black, bold typography
- **Tagline**: "FIND & CLIP WITH AI" (with "CLIP" highlighted in yellow)
- **Style**: Neo-brutalist design with bold colors, thick borders, and geometric elements

## Color Palette

### Primary Colors
- **Red**: `#ef4444` (red-500) - Primary brand color, used for main CTAs and logo
- **Yellow**: `#facc15` (yellow-400) - Accent color for highlights and secondary CTAs
- **Black**: `#000000` - Text, borders, and strong contrast elements
- **White**: `#ffffff` - Background color

### Secondary Colors
- **Blue**: `#3b82f6` (blue-500) - Information and trust elements
- **Green**: `#4ade80` (green-400) - Success states and positive messaging
- **Purple**: `#a855f7` (purple-400) - AI/technology features
- **Gray**: `#e5e7eb` (gray-200) - Neutral sections and backgrounds

### Pastel Accent Colors (for examples/highlights)
- **Yellow Pastel**: `#fef3c7` (yellow-200)
- **Green Pastel**: `#bbf7d0` (green-200)
- **Blue Pastel**: `#bfdbfe` (blue-200)
- **Pink Pastel**: `#fbcfe8` (pink-200)
- **Orange Pastel**: `#fed7aa` (orange-200)
- **Cyan Pastel**: `#a7f3d0` (cyan-200)

## Typography

### Font Settings
- **Base Font Size**: `14px` (set in CSS custom properties)
- **Font Weight**: 
  - Normal text: `400` (font-normal)
  - Important text: `500` (font-medium) 
  - Headlines/CTAs: `900` (font-black)

### Typography Scale
- **Hero Headlines**: `text-6xl lg:text-7xl` (96px/112px) + `font-black`
- **Section Headlines**: `text-5xl lg:text-6xl` (48px/60px) + `font-black`
- **Subsection Headers**: `text-3xl` (30px) + `font-black`
- **Card Headers**: `text-xl` (20px) + `font-black`
- **Body Text**: `text-xl` (20px) for hero descriptions, `text-base` (16px) for regular content
- **Navigation**: `text-lg` (18px) + `font-black`
- **Small Text**: `text-sm` (14px) for examples
- **Micro Text**: `text-xs` (12px) + `font-black` for labels

## Layout & Spacing

### Container
- **Max Width**: `max-w-6xl` (1152px)
- **Horizontal Padding**: `px-6` (24px)
- **Vertical Padding**: `py-16 lg:py-24` (64px/96px for sections)

### Grid Systems
- **Features**: `grid md:grid-cols-2 lg:grid-cols-4`
- **Hero**: `grid lg:grid-cols-2`
- **Content**: `gap-8` (32px) or `gap-12` (48px) for hero

### Spacing Scale
- **Small gaps**: `gap-4` (16px)
- **Medium gaps**: `gap-8` (32px)
- **Large gaps**: `gap-12` (48px)
- **Section spacing**: `space-y-8` (32px)

## Borders & Shadows

### Border Style
- **Thickness**: `border-4` (4px) for main elements, `border-3` (3px) for buttons, `border-2` (2px) for smaller elements
- **Color**: Always `border-black`
- **Style**: Solid, sharp corners (no rounded borders in main design)

### Shadow System
- **Button Shadows**: `shadow-[4px_4px_0px_0px_theme(colors.black)]`
- **Card Shadows**: `shadow-[8px_8px_0px_0px_theme(colors.black)]`
- **All shadows**: Hard, geometric shadows using black color, no blur

## Transform & Animation

### Rotation System
- **Small rotation**: `rotate-1` (1 degree) - Used sparingly after feedback
- **Medium rotation**: `rotate-2` (2 degrees)
- **Reverse rotation**: `-rotate-1`, `-rotate-2`
- **Notable**: Most elements are now straight after design evolution

### Hover Effects
- **Button Translate**: `hover:translate-x-1 hover:translate-y-1` (4px offset)
- **Card Straightening**: `hover:rotate-0` (cards rotate to straight on hover)
- **Color Changes**: `hover:bg-red-600` for red buttons, `hover:bg-yellow-500` for yellow buttons
- **Opacity**: `hover:opacity-80` for clickable logos

### Transitions
- **Standard**: `transition-transform duration-300`
- **All properties**: `transition-all` for buttons
- **Color transitions**: `transition-colors`

## Interactive Elements

### Buttons

#### Primary CTA (Red)
```css
bg-red-500 hover:bg-red-600 text-white border-4 border-black font-black 
transform hover:translate-x-1 hover:translate-y-1 transition-transform 
shadow-[4px_4px_0px_0px_theme(colors.black)]
```

#### Secondary CTA (Yellow)
```css
bg-yellow-400 hover:bg-yellow-500 text-black border-3 border-black font-black 
transform hover:translate-x-1 hover:translate-y-1 transition-transform 
shadow-[4px_4px_0px_0px_theme(colors.black)]
```

#### Outline Button
```css
border-3 border-black bg-white text-black hover:bg-gray-100
```

### Header
- **Background**: `bg-white border-b-4 border-black sticky top-0 z-50`
- **Logo**: Red background box + brain icon + black text
- **Navigation**: Black text with red hover states

### Cards/Sections

#### Colored Feature Cards
```css
bg-[color]-400 border-4 border-black p-6 transform [rotation] 
hover:rotate-0 transition-transform duration-300 
shadow-[8px_8px_0px_0px_theme(colors.black)]
```

#### Info Sections
```css
bg-gray-200 border-4 border-black p-8
```

#### Highlight Boxes
```css
bg-[accent-color] border-4 border-black p-4 transform rotate-1
```

## Content Patterns

### Headlines
- Use ALL CAPS for maximum impact
- Include action words: "FIND", "CLIP", "SEARCH", "INSTANT"
- Add exclamation points for emphasis: "FIND ANYTHING IN SECONDS!"

### Call-to-Actions
- Action-oriented: "SEARCH & CLIP", "TRY AI SEARCH"
- Include relevant icons (Search, Sparkles, etc.)
- Use imperative verbs

### Feature Lists
- Start with checkmarks: "✓"
- Use descriptive ALL CAPS phrases
- Group related features together

### Example Content
- Use quotation marks for search examples
- Show realistic but simple search terms
- Use colorful backgrounds for visual separation

## Icons
- **Source**: Lucide React icons
- **Style**: Bold, simple line icons
- **Key Icons**: Brain (logo), Search, Sparkles, Menu, Zap, Shield
- **Size**: `h-6 w-6` for header, `h-12 w-12` for features, `h-16 w-16` for large displays

## Responsive Behavior
- **Mobile-first**: Start with mobile layout, enhance for larger screens
- **Breakpoints**: Use `md:` (768px) and `lg:` (1024px)
- **Typography**: Scale up headline sizes on larger screens
- **Grid**: Stack on mobile, grid on desktop
- **Navigation**: Hide navigation on mobile, show hamburger menu

## Accessibility
- **Contrast**: High contrast with black borders and text
- **Focus states**: `focus-visible:ring-ring/50 focus-visible:ring-[3px]`
- **Semantic HTML**: Proper heading hierarchy, button elements
- **Alt text**: Descriptive text for all visual elements

## Implementation Tips
1. **Always use black borders** - 4px for main elements, 3px for buttons, 2px for small elements
2. **Maintain high contrast** - White backgrounds, black text, bright accent colors
3. **Use geometric shadows** - Hard, offset shadows without blur
4. **Apply transforms sparingly** - Small rotations (1-2 degrees max) or keep straight
5. **Bold typography** - font-black for headlines, font-medium for body text
6. **Consistent spacing** - Use the 8px grid system (multiples of 8)
7. **Hover animations** - Small translates (4px) and color changes
8. **ALL CAPS for impact** - Headlines and CTAs should be uppercase