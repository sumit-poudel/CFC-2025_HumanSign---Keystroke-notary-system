# HumanSign---Keystroke-notary-system
Existing AI detectors detect the final content and  verify ai content which is easily broken  but we analyse the process  , how the file created . This unique approach can solve this problem. 

```
src/
├── app/                    # Next.js App Router pages
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Main application
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── NotaryPage.tsx     # Document creation interface
│   ├── DecoderPage.tsx    # File verification interface
│   ├── AnalysisBreakdown.tsx # Detailed analysis view
│   └── charts/            # Data visualization components
├── hooks/                 # Custom React hooks
│   └── useBiometricCapture.ts # Keystroke tracking logic
├── lib/                   # Core business logic
│   ├── fileHandler.ts     # ZIP file creation/parsing
│   ├── analysisEngine.ts  # Verification and AI detection
│   ├── aiDetector.ts      # Machine learning patterns
│   └── securityUtils.ts   # Cryptographic functions
└── types/                 # TypeScript definitions
    └── index.ts           # Core interfaces and types
```
