<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 280" width="100%" height="100%">
  <defs>
    
    <pattern id="dotMatrix" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#26262B" />
    </pattern>

    
    <filter id="glyphGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="4" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>

    <filter id="redGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <style>
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Courier New", monospace; }
    
    /* แอนิเมชันไฟแดง REC กระพริบ */
    @keyframes blinkRed {
      0%, 45% { opacity: 1; }
      50%, 95% { opacity: 0.15; }
      100% { opacity: 1; }
    }
    
    /* แอนิเมชันไฟ Glyph วิ่งและสว่างเป็นจังหวะ */
    @keyframes pulseGlyph1 {
      0%, 100% { opacity: 0.2; }
      25%, 55% { opacity: 1; }
    }
    @keyframes pulseGlyph2 {
      0%, 20%, 100% { opacity: 0.18; }
      45%, 75% { opacity: 1; }
    }
    @keyframes pulseGlyph3 {
      0%, 40%, 100% { opacity: 0.18; }
      65%, 90% { opacity: 1; }
    }
    @keyframes scanDash {
      0% { stroke-dashoffset: 240; }
      50% { stroke-dashoffset: 0; }
      100% { stroke-dashoffset: -240; }
    }
    @keyframes cursorBlink {
      0%, 49% { opacity: 1; }
      50%, 100% { opacity: 0; }
    }

    .rec-dot { animation: blinkRed 2s infinite; }
    .glyph-ring { animation: pulseGlyph1 4s ease-in-out infinite; }
    .glyph-diag { animation: pulseGlyph2 4s ease-in-out infinite; }
    .glyph-stem { animation: pulseGlyph3 4s ease-in-out infinite; }
    .glyph-scan { stroke-dasharray: 60 180; animation: scanDash 3.5s linear infinite; }
    .cursor { animation: cursorBlink 1s step-end infinite; }
  </style>

  
  <rect width="900" height="280" rx="14" fill="#0A0A0C" stroke="#242429" stroke-width="1.5" />
  <rect x="8" y="8" width="884" height="264" rx="10" fill="url(#dotMatrix)" />

  
  <g stroke="#52525B" stroke-width="1.5" fill="none">
    <path d="M 24 34 L 24 24 L 34 24" />
    <path d="M 876 34 L 876 24 L 866 24" />
    <path d="M 24 246 L 24 256 L 34 256" />
    <path d="M 876 246 L 876 256 L 866 256" />
  </g>

  
  <circle cx="52" cy="46" r="5" fill="#D71921" filter="url(#redGlow)" class="rec-dot" />
  <text x="66" y="50" fill="#D71921" font-size="12" font-weight="700" letter-spacing="2" class="mono">REC // PORTFOLIO_OS v2.6</text>
  <text x="530" y="50" fill="#52525B" font-size="11" letter-spacing="1.5" class="mono">[ BKK // 13.75°N 100.50°E ]</text>

  
  <line x1="46" y1="68" x2="580" y2="68" stroke="#1F1F24" stroke-width="1" />

  
  <text x="46" y="132" fill="#F4F4F5" font-size="44" font-weight="700" letter-spacing="4" class="mono">THENOOB00333</text>
  <text x="46" y="166" fill="#A1A1AA" font-size="15" letter-spacing="2.5" class="mono">SOFTWARE DEVELOPER  /  WEB &amp; CREATIVE TECH</text>

  
  <rect x="46" y="198" width="12" height="12" fill="#D71921" />
  <rect x="64" y="198" width="12" height="12" fill="#F4F4F5" class="glyph-ring" />
  <rect x="82" y="198" width="12" height="12" fill="#F4F4F5" class="glyph-diag" />
  <rect x="100" y="198" width="12" height="12" fill="#F4F4F5" class="glyph-stem" />
  <rect x="118" y="198" width="12" height="12" fill="#27272A" />
  <rect x="136" y="198" width="12" height="12" fill="#27272A" />

  <text x="164" y="209" fill="#71717A" font-size="12" letter-spacing="1.5" class="mono">STATUS: BUILDING PROJECTS_</text>
  <rect x="374" y="197" width="8" height="14" fill="#D71921" class="cursor" />

  
  <g transform="translate(740, 140)">
    
    <path d="M -38 -42 A 56 56 0 1 0 38 -42" fill="none" stroke="#1F1F24" stroke-width="10" stroke-linecap="round" />
    <path d="M -26 48 A 56 56 0 0 1 -38 -42" fill="none" stroke="#1F1F24" stroke-width="10" stroke-linecap="round" />
    <line x1="52" y1="-88" x2="92" y2="-56" stroke="#1F1F24" stroke-width="10" stroke-linecap="round" />
    <line x1="0" y1="72" x2="0" y2="96" stroke="#1F1F24" stroke-width="10" stroke-linecap="round" />
    <circle cx="0" cy="114" r="5" fill="#1F1F24" />

    
    <path d="M -38 -42 A 56 56 0 1 0 38 -42" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" filter="url(#glyphGlow)" class="glyph-ring" />
    <path d="M -38 -42 A 56 56 0 1 0 38 -42" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" class="glyph-scan" />
    
    
    <line x1="52" y1="-88" x2="92" y2="-56" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" filter="url(#glyphGlow)" class="glyph-diag" />
    
    
    <line x1="0" y1="72" x2="0" y2="96" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" filter="url(#glyphGlow)" class="glyph-stem" />
    <circle cx="0" cy="114" r="5" fill="#FFFFFF" filter="url(#glyphGlow)" class="glyph-stem" />

    
    <circle cx="0" cy="0" r="6" fill="#D71921" filter="url(#redGlow)" class="rec-dot" />
    <circle cx="0" cy="0" r="22" fill="none" stroke="#27272A" stroke-width="1" stroke-dasharray="3 3" />
  </g>
</svg>
